import json,sys,tempfile,unittest,zipfile
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from dataeater_builder import hierarchy as h,packaging as p
from dataeater_builder.chunker import Page,chunk_pages
class HierarchyTests(unittest.TestCase):
 def test_shared_validation_and_emitter_vectors(self):
  v=json.loads(Path(__file__).with_name('hierarchy-vectors.json').read_text())
  for c in v['cases']:
   try:h.validate(c['value'],v['source_id'],v['chunks']);accepted=True
   except (ValueError,TypeError):accepted=False
   self.assertEqual(c['accepted'],accepted,c['name'])
  self.assertEqual(v['expected_emitter'],h.from_chunks('mx','Invented MX workshop manual',v['chunks'],7,'bookmark'))
 def test_final_passage_ids_and_plain_metadata(self):
  with tempfile.TemporaryDirectory() as temp:
   out=Path(temp)/'test.dataeater';build=p.DatabaseBuild('invented-hierarchy','Invented')
   for sid in ('s1','s2'):
    build.sources.append(p.SourceRecord(sid,sid,hierarchy_origin='bookmark'));build.chunks+=chunk_pages([Page(1,'SERVICE\n'+'Original source text. '*20,section_paths={'SERVICE':'SERVICE'})],source_id=sid,start_number=1)
   p.write_database(build,out);self.assertEqual([],p.verify_database(out));m,data=p.read_package(out);sources=json.loads(data['sources.json']);chunks=[json.loads(x) for x in data['chunks.jsonl'].splitlines()]
   self.assertEqual(['c001','c002'],[c['id'] for c in chunks]);self.assertEqual(2,len(h.Index(sources,chunks).sources))
 def test_existing_format_example_opens(self):
  path=Path(__file__).resolve().parents[2]/'examples/hierarchy/invented_hierarchy.dataeater';self.assertEqual([],p.verify_database(path))
 def test_automatic_capacity_limit_keeps_text(self):
  b=p.DatabaseBuild('deep','Deep');b.sources=[p.SourceRecord('s','Deep',hierarchy_origin='bookmark')]
  from dataeater_builder.chunker import Chunk
  context=' > '.join('Level '+str(i) for i in range(12));b.chunks=[Chunk('Original text.',1,1,source_id='s',search_context=context)]
  h.attach(b);self.assertEqual('Original text.',b.chunks[0].text);self.assertFalse(b.sources[0].hierarchy);self.assertEqual('omitted',b.sources[0].preparation_quality['hierarchy_review']['status'])
if __name__=='__main__':unittest.main()
