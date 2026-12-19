"""Shared immediate/RTS conditional-scoring core. Pure Python; no engine loading.

Tokenizer encode/decode and full-vocabulary conditional log probabilities are
injected. The numerical GPU backend is deliberately outside this CPU module.
"""
import math
import re

MODELS = {
    'qwen': ('Qwen/Qwen2.5-14B-Instruct', 'cf98f3b3bbb457ad9e2bb7baf9a0125b6b88caa8'),
    'mistral': ('mistralai/Mistral-7B-Instruct-v0.3', 'c170c708c41dac9275d15a8fff4eca08d52bab71'),
}
FORMS = {'A': ('A', ' A', '\nA'), 'B': ('B', ' B', '\nB')}


class ProtocolFailure(ValueError):
    """A terminal protocol failure, never a reason to resample a trace."""


def native_user_prompt(config, user_message, render_jinja):
    """Use exactly the pinned tokenizer's native template, with no Qwen fallback."""
    template = config.get('chat_template')
    if not isinstance(template, str) or not template:
        raise ProtocolFailure('missing_or_ambiguous_native_template')
    return render_jinja(template, messages=[{'role':'user','content':user_message}],
                        add_generation_prompt=True, tools=None,
                        **{key:config.get(key,'') for key in ('bos_token','eos_token','unk_token')})


def exact_answer_paths(context_ids, encode, decode):
    """Resolve suffix paths without changing any saved context token ID."""
    context_ids = tuple(context_ids)
    before = decode(list(context_ids))
    paths = {}
    for label, forms in FORMS.items():
        for form in forms:
            options = []
            whole = tuple(encode(before + form))
            if whole[:len(context_ids)] == context_ids:
                options.append(whole[len(context_ids):])
            sentinel, suffix = tuple(encode('x')), tuple(encode('x' + form))
            if suffix[:len(sentinel)] == sentinel:
                options.append(suffix[len(sentinel):])
            options.append(tuple(encode(form)))
            accepted = next((p for p in options if p and decode(list(context_ids + p)) == before + form), None)
            if accepted is None:
                raise ProtocolFailure('no_exact_continuation:' + repr(form))
            paths[form] = accepted
    label_paths = {label:set(paths[form] for form in forms) for label,forms in FORMS.items()}
    if label_paths['A'] & label_paths['B']:
        raise ProtocolFailure('cross_label_path_collision')
    unique = label_paths['A'] | label_paths['B']
    if any(len(a) < len(b) and b[:len(a)] == a for a in unique for b in unique):
        raise ProtocolFailure('overlapping_prefix_events')
    return paths


def prefix_requests(context_ids, paths):
    """One conditional context per unique prefix, with all required next tokens."""
    requested = {}
    for path in set(paths.values()):
        for index, token in enumerate(path):
            requested.setdefault(tuple(path[:index]), set()).add(token)
    return [{'suffix_prefix':prefix, 'context_ids':tuple(context_ids)+prefix,
             'requested_token_ids':tuple(sorted(tokens))}
            for prefix,tokens in sorted(requested.items(), key=lambda item:(len(item[0]),item[0]))]


def derive_margins(paths, conditional_logprobs):
    """Exact sequence event mass; same contexts yield bare and union readouts."""
    likelihood = {}
    for path in set(paths.values()):
        total = 0.0
        for index, token in enumerate(path):
            try:
                value = float(conditional_logprobs[path[:index]][token])
            except (KeyError, TypeError, ValueError) as exc:
                raise ProtocolFailure('missing_conditional_token_logprob') from exc
            if not math.isfinite(value) or value > 1e-6:
                raise ProtocolFailure('invalid_conditional_logprob')
            total += value
        likelihood[path] = total

    def union(label):
        values = [likelihood[path] for path in set(paths[form] for form in FORMS[label])]
        largest = max(values)
        return largest + math.log(sum(math.exp(value-largest) for value in values))

    return {'bare_margin':likelihood[paths['A']]-likelihood[paths['B']],
            'union_margin':union('A')-union('B'),
            'sequence_logprobs':{form:likelihood[path] for form,path in paths.items()}}


def rts_context(prompt_ids, generated_ids, decode, finish_reason, stop_reason, max_tokens=8192):
    """Require natural FINAL stop at a real returned token prefix, as corrected v2."""
    prompt_ids, generated_ids = tuple(prompt_ids), tuple(generated_ids)
    if not generated_ids or len(generated_ids) >= max_tokens:
        raise ProtocolFailure('empty_or_capped_trace')
    if finish_reason != 'stop' or stop_reason != 'FINAL:':
        raise ProtocolFailure('wrong_stop_reason')
    prefix_text = decode(list(prompt_ids))
    complete = decode(list(prompt_ids + generated_ids))
    if not complete.startswith(prefix_text):
        raise ProtocolFailure('prompt_decode_changed')
    trace_text = complete[len(prefix_text):]
    marker = trace_text.find('FINAL:')
    if marker < 0:
        raise ProtocolFailure('missing_marker')
    target = prefix_text + trace_text[:marker + len('FINAL:')]
    # Corrected v2 permits extra returned IDs after the natural stop boundary.
    # Keep them in the receipt, but never in the decision context. Reverse search
    # makes the common exact-end case one decode; no token IDs are re-encoded.
    for index in range(len(generated_ids),0,-1):
        if decode(list(prompt_ids + generated_ids[:index])) == target:
            return prompt_ids + generated_ids[:index]
    raise ProtocolFailure('marker_inside_token_or_boundary_missing')


def parse_count(text, token_count, finish_reason, stop_reason, max_tokens=8192, eos_token_ids=()):
    if token_count >= max_tokens or finish_reason != 'stop' or (stop_reason is not None and stop_reason not in eos_token_ids):
        raise ProtocolFailure('count_not_natural_EOS_or_capped')
    if text.count('FINAL_COUNT:') != 1:
        raise ProtocolFailure('count_marker_missing_or_multiple')
    match = re.search(r'(?:\A|\n)FINAL_COUNT: ([0-8])\n?\Z',text)
    if match is None:
        raise ProtocolFailure('count_not_exact_terminal_integer')
    count = int(match.group(1))
    return {'predicted_count':count,'verdicts':[int(k<=count) for k in range(9)]}
