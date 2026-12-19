from collections import namedtuple

Extension = namedtuple('Extension', 'name strength')

def Strongest_Extension(class_name, extensions):
    extension_strengths = [Extension(name=ext, strength=len(ext.upper()) - len(ext.lower())) for ext in extensions]
    strongest_extension = max(extension_strengths, key=lambda ext: ext.strength)
    return f"{class_name}.{strongest_extension.name}"
