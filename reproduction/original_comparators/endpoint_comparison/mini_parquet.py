from thrift.transport.TTransport import TMemoryBuffer
from thrift.protocol.TCompactProtocol import TCompactProtocol
from thrift.Thrift import TType
import struct, math

# Parquet enums
TYPE_BOOLEAN=0; TYPE_INT32=1; TYPE_INT64=2; TYPE_INT96=3; TYPE_FLOAT=4; TYPE_DOUBLE=5; TYPE_BYTE_ARRAY=6; TYPE_FIXED_LEN_BYTE_ARRAY=7
ENC_PLAIN=0; ENC_PLAIN_DICTIONARY=2; ENC_RLE=3; ENC_BIT_PACKED=4; ENC_DELTA_BINARY_PACKED=5; ENC_DELTA_LENGTH_BYTE_ARRAY=6; ENC_DELTA_BYTE_ARRAY=7; ENC_RLE_DICTIONARY=8
PAGE_DATA=0; PAGE_INDEX=1; PAGE_DICTIONARY=2; PAGE_DATA_V2=3
CODEC_UNCOMPRESSED=0; CODEC_SNAPPY=1; CODEC_GZIP=2; CODEC_BROTLI=4


def skip_any(p,t):
    if t==TType.BOOL: p.readBool()
    elif t==TType.BYTE: p.readByte()
    elif t==TType.I16: p.readI16()
    elif t==TType.I32: p.readI32()
    elif t==TType.I64: p.readI64()
    elif t==TType.DOUBLE: p.readDouble()
    elif t==TType.STRING: p.readBinary()
    elif t==TType.STRUCT:
        p.readStructBegin()
        while True:
            _,ft,_=p.readFieldBegin()
            if ft==TType.STOP: break
            skip_any(p,ft); p.readFieldEnd()
        p.readStructEnd()
    elif t==TType.MAP:
        kt,vt,n=p.readMapBegin()
        for _ in range(n): skip_any(p,kt); skip_any(p,vt)
        p.readMapEnd()
    elif t==TType.SET:
        et,n=p.readSetBegin()
        for _ in range(n): skip_any(p,et)
        p.readSetEnd()
    elif t==TType.LIST:
        et,n=p.readListBegin()
        for _ in range(n): skip_any(p,et)
        p.readListEnd()
    else: raise ValueError(f'unknown thrift type {t}')


def read_schema_element(p):
    out={}; p.readStructBegin()
    while True:
        _,t,fid=p.readFieldBegin()
        if t==TType.STOP: break
        if fid==1 and t==TType.I32: out['type']=p.readI32()
        elif fid==2 and t==TType.I32: out['type_length']=p.readI32()
        elif fid==3 and t==TType.I32: out['repetition_type']=p.readI32()
        elif fid==4 and t==TType.STRING: out['name']=p.readString()
        elif fid==5 and t==TType.I32: out['num_children']=p.readI32()
        elif fid==6 and t==TType.I32: out['converted_type']=p.readI32()
        else: skip_any(p,t)
        p.readFieldEnd()
    p.readStructEnd(); return out


def read_col_meta(p):
    out={}; p.readStructBegin()
    while True:
        _,t,fid=p.readFieldBegin()
        if t==TType.STOP: break
        if fid==1: out['type']=p.readI32()
        elif fid==2:
            et,n=p.readListBegin(); out['encodings']=[p.readI32() for _ in range(n)]; p.readListEnd()
        elif fid==3:
            et,n=p.readListBegin(); out['path']=[p.readString() for _ in range(n)]; p.readListEnd()
        elif fid==4: out['codec']=p.readI32()
        elif fid==5: out['num_values']=p.readI64()
        elif fid==6: out['total_uncompressed_size']=p.readI64()
        elif fid==7: out['total_compressed_size']=p.readI64()
        elif fid==9: out['data_page_offset']=p.readI64()
        elif fid==10: out['index_page_offset']=p.readI64()
        elif fid==11: out['dictionary_page_offset']=p.readI64()
        else: skip_any(p,t)
        p.readFieldEnd()
    p.readStructEnd(); return out


def read_col_chunk(p):
    out={}; p.readStructBegin()
    while True:
        _,t,fid=p.readFieldBegin()
        if t==TType.STOP: break
        if fid==1 and t==TType.STRING: out['file_path']=p.readString()
        elif fid==2: out['file_offset']=p.readI64()
        elif fid==3 and t==TType.STRUCT: out['meta']=read_col_meta(p)
        else: skip_any(p,t)
        p.readFieldEnd()
    p.readStructEnd(); return out


def read_row_group(p):
    out={}; p.readStructBegin()
    while True:
        _,t,fid=p.readFieldBegin()
        if t==TType.STOP: break
        if fid==1:
            et,n=p.readListBegin(); out['columns']=[read_col_chunk(p) for _ in range(n)]; p.readListEnd()
        elif fid==2: out['total_byte_size']=p.readI64()
        elif fid==3: out['num_rows']=p.readI64()
        elif fid==6: out['total_compressed_size']=p.readI64()
        else: skip_any(p,t)
        p.readFieldEnd()
    p.readStructEnd(); return out


def read_footer_bytes(data):
    assert data[:4]==b'PAR1' and data[-4:]==b'PAR1'
    flen=struct.unpack('<I',data[-8:-4])[0]
    meta=data[-8-flen:-8]
    p=TCompactProtocol(TMemoryBuffer(meta)); out={}; p.readStructBegin()
    while True:
        _,t,fid=p.readFieldBegin()
        if t==TType.STOP: break
        if fid==1: out['version']=p.readI32()
        elif fid==2:
            et,n=p.readListBegin(); out['schema']=[read_schema_element(p) for _ in range(n)]; p.readListEnd()
        elif fid==3: out['num_rows']=p.readI64()
        elif fid==4:
            et,n=p.readListBegin(); out['row_groups']=[read_row_group(p) for _ in range(n)]; p.readListEnd()
        elif fid==6: out['created_by']=p.readString()
        else: skip_any(p,t)
        p.readFieldEnd()
    p.readStructEnd(); out['footer_len']=flen; return out


def read_footer(path): return read_footer_bytes(open(path,'rb').read())


def read_data_page_header(p):
    out={}; p.readStructBegin()
    while True:
        _,t,fid=p.readFieldBegin()
        if t==TType.STOP: break
        if fid==1: out['num_values']=p.readI32()
        elif fid==2: out['encoding']=p.readI32()
        elif fid==3: out['definition_level_encoding']=p.readI32()
        elif fid==4: out['repetition_level_encoding']=p.readI32()
        else: skip_any(p,t)
        p.readFieldEnd()
    p.readStructEnd(); return out


def read_dict_page_header(p):
    out={}; p.readStructBegin()
    while True:
        _,t,fid=p.readFieldBegin()
        if t==TType.STOP: break
        if fid==1: out['num_values']=p.readI32()
        elif fid==2: out['encoding']=p.readI32()
        elif fid==3: out['is_sorted']=p.readBool()
        else: skip_any(p,t)
        p.readFieldEnd()
    p.readStructEnd(); return out


def read_data_page_header_v2(p):
    out={}; p.readStructBegin()
    while True:
        _,t,fid=p.readFieldBegin()
        if t==TType.STOP: break
        if fid==1: out['num_values']=p.readI32()
        elif fid==2: out['num_nulls']=p.readI32()
        elif fid==3: out['num_rows']=p.readI32()
        elif fid==4: out['encoding']=p.readI32()
        elif fid==5: out['definition_levels_byte_length']=p.readI32()
        elif fid==6: out['repetition_levels_byte_length']=p.readI32()
        elif fid==7: out['is_compressed']=p.readBool()
        else: skip_any(p,t)
        p.readFieldEnd()
    p.readStructEnd(); return out


def read_page_header(buf):
    tr=TMemoryBuffer(buf); p=TCompactProtocol(tr); out={}; p.readStructBegin()
    while True:
        _,t,fid=p.readFieldBegin()
        if t==TType.STOP: break
        if fid==1: out['type']=p.readI32()
        elif fid==2: out['uncompressed_page_size']=p.readI32()
        elif fid==3: out['compressed_page_size']=p.readI32()
        elif fid==4: out['crc']=p.readI32()
        elif fid==5 and t==TType.STRUCT: out['data_page_header']=read_data_page_header(p)
        elif fid==7 and t==TType.STRUCT: out['dictionary_page_header']=read_dict_page_header(p)
        elif fid==8 and t==TType.STRUCT: out['data_page_header_v2']=read_data_page_header_v2(p)
        else: skip_any(p,t)
        p.readFieldEnd()
    p.readStructEnd(); return out, tr._buffer.tell()


def read_uvarint(data,pos=0):
    x=0; shift=0
    while True:
        b=data[pos]; pos+=1; x |= (b & 0x7f)<<shift
        if not b&0x80: return x,pos
        shift += 7
        if shift>63: raise ValueError('varint too long')


def snappy_decompress(data):
    expected,pos=read_uvarint(data,0); out=bytearray()
    n=len(data)
    while pos<n and len(out)<expected:
        tag=data[pos]; pos+=1; typ=tag&3
        if typ==0:
            l=tag>>2
            if l<60: length=l+1
            else:
                nb=l-59
                if pos+nb>n: raise ValueError('snappy literal len truncated')
                length=int.from_bytes(data[pos:pos+nb],'little')+1; pos+=nb
            out.extend(data[pos:pos+length]); pos+=length
        elif typ==1:
            length=4+((tag>>2)&0x7)
            offset=((tag & 0xE0)<<3) | data[pos]; pos+=1
            if offset<=0 or offset>len(out): raise ValueError(('bad offset',offset,len(out)))
            for _ in range(length): out.append(out[-offset])
        elif typ==2:
            length=1+(tag>>2); offset=int.from_bytes(data[pos:pos+2],'little'); pos+=2
            if offset<=0 or offset>len(out): raise ValueError(('bad offset',offset,len(out)))
            for _ in range(length): out.append(out[-offset])
        else:
            length=1+(tag>>2); offset=int.from_bytes(data[pos:pos+4],'little'); pos+=4
            if offset<=0 or offset>len(out): raise ValueError(('bad offset',offset,len(out)))
            for _ in range(length): out.append(out[-offset])
    if len(out)!=expected: raise ValueError(f'snappy expected {expected} got {len(out)}')
    return bytes(out)


def decompress(codec,data,expected=None):
    if codec==CODEC_UNCOMPRESSED: out=data
    elif codec==CODEC_SNAPPY: out=snappy_decompress(data)
    elif codec==CODEC_GZIP:
        import gzip; out=gzip.decompress(data)
    elif codec==CODEC_BROTLI:
        import brotli; out=brotli.decompress(data)
    else: raise NotImplementedError(f'codec {codec}')
    if expected is not None and len(out)!=expected:
        raise ValueError(f'decomp len {len(out)} != {expected}')
    return out


def bit_width(maxv): return maxv.bit_length()


def unpack_lsb_bits(data,bw,count):
    if bw==0: return [0]*count
    vals=[]; bitpos=0; mask=(1<<bw)-1
    for _ in range(count):
        byte=bitpos>>3; shift=bitpos&7
        # read up to 8 bytes enough
        chunk=int.from_bytes(data[byte:byte+8],'little')
        vals.append((chunk>>shift)&mask)
        bitpos += bw
    return vals


def decode_rle_bitpacked(data,bw,count):
    vals=[]; pos=0; n=len(data); width_bytes=(bw+7)//8
    while pos<n and len(vals)<count:
        header,pos=read_uvarint(data,pos)
        if header & 1 == 0:
            run=header>>1
            if bw==0: val=0
            else:
                val=int.from_bytes(data[pos:pos+width_bytes],'little'); pos+=width_bytes
            vals.extend([val]*min(run,count-len(vals)))
        else:
            groups=header>>1; run=groups*8; nbytes=groups*bw
            chunk=data[pos:pos+nbytes]; pos+=nbytes
            take=min(run,count-len(vals))
            vals.extend(unpack_lsb_bits(chunk,bw,take))
    if len(vals)<count: raise ValueError(f'rle decoded {len(vals)} of {count}, bw {bw}, bytes {len(data)}')
    return vals[:count]


def decode_plain(data,ptype,count,type_length=None):
    if ptype==TYPE_INT32: return list(struct.unpack('<'+'i'*count,data[:4*count]))
    if ptype==TYPE_INT64: return list(struct.unpack('<'+'q'*count,data[:8*count]))
    if ptype==TYPE_FLOAT: return list(struct.unpack('<'+'f'*count,data[:4*count]))
    if ptype==TYPE_DOUBLE: return list(struct.unpack('<'+'d'*count,data[:8*count]))
    if ptype==TYPE_BOOLEAN: return unpack_lsb_bits(data,1,count)
    if ptype==TYPE_BYTE_ARRAY:
        out=[]; pos=0
        for _ in range(count):
            l=struct.unpack_from('<I',data,pos)[0]; pos+=4
            b=data[pos:pos+l]; pos+=l
            try: out.append(b.decode('utf-8'))
            except UnicodeDecodeError: out.append(b)
        return out
    if ptype==TYPE_FIXED_LEN_BYTE_ARRAY:
        if type_length is None: raise ValueError('type_length required')
        return [data[i*type_length:(i+1)*type_length] for i in range(count)]
    raise NotImplementedError(f'plain type {ptype}')


def parse_schema_levels(schema):
    # Handles the flat schemas used here: root followed by primitive optional columns.
    root=schema[0]
    if root.get('num_children') != len(schema)-1:
        raise NotImplementedError('nested schema')
    out={}
    for e in schema[1:]:
        rep=e.get('repetition_type',0)
        max_def=1 if rep==1 else 0 # OPTIONAL=1
        max_rep=1 if rep==2 else 0 # REPEATED=2 (not expected)
        out[e['name']]={'type':e['type'],'type_length':e.get('type_length'),'max_def':max_def,'max_rep':max_rep,'converted_type':e.get('converted_type')}
    return out


def read_column_chunk(filedata,meta,schema_info):
    ptype=meta['type']; codec=meta['codec']; num_total=meta['num_values']
    start=meta.get('dictionary_page_offset',meta['data_page_offset'])
    if start is None: start=meta['data_page_offset']
    pos=start; dictionary=None; out=[]
    max_def=schema_info['max_def']; max_rep=schema_info['max_rep']; type_length=schema_info.get('type_length')
    # Process pages until logical values count reaches num_total.
    logical_seen=0
    while logical_seen < num_total:
        hdr,hsize=read_page_header(filedata[pos:])
        pos += hsize
        comp=filedata[pos:pos+hdr['compressed_page_size']]; pos += hdr['compressed_page_size']
        ptype_page=hdr['type']
        if ptype_page==PAGE_DICTIONARY:
            raw=decompress(codec,comp,hdr['uncompressed_page_size'])
            dh=hdr['dictionary_page_header']; dictionary=decode_plain(raw,ptype,dh['num_values'],type_length)
        elif ptype_page==PAGE_DATA:
            raw=decompress(codec,comp,hdr['uncompressed_page_size'])
            dh=hdr['data_page_header']; nvals=dh['num_values']; logical_seen += nvals
            q=0
            # repetition levels, then definition levels. RLE levels in data page v1 are prefixed with 4-byte byte length.
            if max_rep>0:
                blen=struct.unpack_from('<I',raw,q)[0]; q+=4+blen
            defined=nvals
            if max_def>0:
                blen=struct.unpack_from('<I',raw,q)[0]; q+=4
                defdata=raw[q:q+blen]; q+=blen
                defs=decode_rle_bitpacked(defdata,bit_width(max_def),nvals)
                defined=sum(1 for d in defs if d==max_def)
            enc=dh['encoding']; vals_raw=raw[q:]
            if enc in (ENC_RLE_DICTIONARY,ENC_PLAIN_DICTIONARY):
                bw=vals_raw[0]; idx=decode_rle_bitpacked(vals_raw[1:],bw,defined)
                vals=[dictionary[i] for i in idx]
            elif enc==ENC_PLAIN:
                vals=decode_plain(vals_raw,ptype,defined,type_length)
            else: raise NotImplementedError(f'data encoding {enc}')
            if max_def>0 and defined<nvals:
                it=iter(vals); full=[]
                for d in defs: full.append(next(it) if d==max_def else None)
                vals=full
            out.extend(vals)
        elif ptype_page==PAGE_DATA_V2:
            dh=hdr['data_page_header_v2']; nvals=dh['num_values']; logical_seen += nvals
            rep_len=dh['repetition_levels_byte_length']; def_len=dh['definition_levels_byte_length']
            # V2 levels are uncompressed and are included in comp payload; values may be compressed separately.
            repdata=comp[:rep_len]; defdata=comp[rep_len:rep_len+def_len]; valcomp=comp[rep_len+def_len:]
            defined=nvals-dh.get('num_nulls',0)
            defs=None
            if max_def>0:
                defs=decode_rle_bitpacked(defdata,bit_width(max_def),nvals)
                defined=sum(1 for d in defs if d==max_def)
            if dh.get('is_compressed',True):
                expected=hdr['uncompressed_page_size']-rep_len-def_len
                vals_raw=decompress(codec,valcomp,expected)
            else: vals_raw=valcomp
            enc=dh['encoding']
            if enc in (ENC_RLE_DICTIONARY,ENC_PLAIN_DICTIONARY):
                bw=vals_raw[0]; idx=decode_rle_bitpacked(vals_raw[1:],bw,defined); vals=[dictionary[i] for i in idx]
            elif enc==ENC_PLAIN: vals=decode_plain(vals_raw,ptype,defined,type_length)
            else: raise NotImplementedError(f'v2 encoding {enc}')
            if defs is not None and defined<nvals:
                it=iter(vals); full=[]
                for d in defs: full.append(next(it) if d==max_def else None)
                vals=full
            out.extend(vals)
        else:
            # index pages are not expected inline in these chunks; skip safely
            pass
    if len(out)!=num_total:
        raise ValueError(f'column len {len(out)} != {num_total}')
    return out


def read_parquet(path,columns=None):
    data=open(path,'rb').read(); footer=read_footer_bytes(data); schema_map=parse_schema_levels(footer['schema'])
    all_cols={}
    # row groups concatenated
    wanted=set(columns) if columns else None
    for rg in footer['row_groups']:
        for cc in rg['columns']:
            meta=cc['meta']; name=meta['path'][0]
            if wanted is not None and name not in wanted: continue
            vals=read_column_chunk(data,meta,schema_map[name])
            all_cols.setdefault(name,[]).extend(vals)
    return all_cols
