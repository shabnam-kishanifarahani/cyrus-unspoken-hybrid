"""Deterministic minimal SHACL-Core evaluator for the exact features in our shapes.

Not a replacement for pySHACL's full SHACL spec implementation. Supports:
sh:targetClass, sh:targetSubjectsOf, sh:property, sh:path, sh:minCount,
sh:maxCount, sh:class (RDFS subclass closure), sh:datatype, sh:in,
sh:hasValue. Allows local validation if pySHACL cannot be installed.
"""
from rdflib import Graph,RDF,RDFS,Literal,URIRef
from rdflib.collection import Collection
from rdflib.namespace import Namespace, XSD
SH=Namespace('http://www.w3.org/ns/shacl#')

def _class_match(data:Graph,value,cls)->bool:
    visited=set()
    queue=list(data.objects(value,RDF.type))
    while queue:
        kind=queue.pop()
        if kind==cls:return True
        if kind in visited:continue
        visited.add(kind)
        queue.extend(data.objects(kind,RDFS.subClassOf))
    return False

def check_shacl_core(data:Graph,shapes:Graph)->list[str]:
    failures=[]
    for shape in set(shapes.subjects(RDF.type,SH.NodeShape)):
        targets=set()
        for cls in shapes.objects(shape,SH.targetClass):
            targets.update(x for x in data.subjects(RDF.type,None) if _class_match(data,x,cls))
        for pred in shapes.objects(shape,SH.targetSubjectsOf):
            targets.update(data.subjects(pred,None))
        for subject in targets:
            for ps in shapes.objects(shape,SH.property):
                path=next(shapes.objects(ps,SH.path),None)
                if path is None:
                    failures.append(f'{shape} property shape missing sh:path');continue
                vals=list(data.objects(subject,path))
                minimum=next(shapes.objects(ps,SH.minCount),None)
                maximum=next(shapes.objects(ps,SH.maxCount),None)
                if minimum is not None and len(vals)<int(minimum):
                    failures.append(f'{subject} {path}: {len(vals)} < min {minimum}')
                if maximum is not None and len(vals)>int(maximum):
                    failures.append(f'{subject} {path}: {len(vals)} > max {maximum}')
                required_class=next(shapes.objects(ps,SH['class']),None)
                allowed=next(shapes.objects(ps,SH['in']),None)
                allowed_values=set(Collection(shapes,allowed)) if allowed is not None else None
                require_value=next(shapes.objects(ps,SH.hasValue),None)
                require_type=next(shapes.objects(ps,SH.datatype),None)
                if require_value is not None and require_value not in vals:
                    failures.append(f'{subject} {path}: missing sh:hasValue {require_value}')
                for val in vals:
                    if required_class is not None and not _class_match(data,val,required_class):
                        failures.append(f'{subject} {path}: {val} not of class {required_class}')
                    if allowed_values is not None and val not in allowed_values:
                        failures.append(f'{subject} {path}: {val} not in allowed list')
                    if require_type is not None and (not isinstance(val,Literal) or (val.datatype or XSD.string)!=require_type):
                        failures.append(f'{subject} {path}: {val} datatype differs from {require_type}')
    return failures
