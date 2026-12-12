import hashlib,json,sys,unittest,shutil,uuid
from pathlib import Path
from PIL import Image,ImageDraw
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'templates/manga-project/scripts'))
from export_composed_psd import full_affine,render_document,export

class PreservationTests(unittest.TestCase):
    def setUp(self):
        (ROOT/'tmp').mkdir(exist_ok=True);self.root=ROOT/'tmp'/('psd-test-'+uuid.uuid4().hex);self.root.mkdir(mode=0o777)
        im=Image.new('RGBA',(80,60));d=ImageDraw.Draw(im)
        for y in range(60):
            for x in range(80):d.point((x,y),fill=(x*3,y*4,(x+y)*2,128 if x<8 else 255))
        im.save(self.root/'original.png');edited=im.copy();ImageDraw.Draw(edited).rectangle((10,10,20,20),fill='red');edited.save(self.root/'edited.png')
        self.spec=dict(schema_version=1,page=dict(size=[64,64],mode='RGB',dpi=300),panels=[dict(name='コマ01',source='edited.png',original_source='original.png',frame=[8,8,56,56],polygon=[[8,8],[56,8],[56,56],[8,56]],inverse_affine=[1,0,10,0,1,5])],overlays=[])
    def tearDown(self):
        assert self.root.resolve().parent==(ROOT/'tmp').resolve() and self.root.name.startswith('psd-test-')
        shutil.rmtree(self.root)
    def test_full_extent(self):
        im=Image.open(self.root/'original.png');full,pos=full_affine(im,[8,8,56,56],[1,0,10,0,1,5]);self.assertEqual(full.size,(84,64));self.assertEqual(pos,(-4,1));self.assertEqual(full.getpixel((12,12)),im.getpixel((10,10)))
    def test_preview_masks_outside(self):
        im,psd,r=render_document(self.spec,self.root);self.assertIsNone(psd);self.assertEqual(im.getpixel((1,1)),(255,255,255));self.assertFalse(r['panels'][0]['source_pixels_cropped'])
    def test_roundtrip_and_toggle(self):
        from psd_tools import PSDImage
        r=export(self.spec,self.root,Path('test'),True);self.assertTrue(r['verification']['passed'])
        psd=PSDImage.open(self.root/'test.psd');layer=next(l for l in psd.descendants() if l.name.startswith('コマ01 配置'))
        before=layer.composite(viewport=layer.bbox,force=True);layer.mask.disabled=True;after=layer.composite(viewport=layer.bbox,force=True)
        self.assertGreater(sum(after.getchannel('A').tobytes()),sum(before.getchannel('A').tobytes()))
    def test_rotated_full_image(self):
        self.spec['panels'][0]['inverse_affine']=[.8,-.2,12,.2,.8,2]
        r=export(self.spec,self.root,Path('rotated'),True);self.assertTrue(r['verification']['passed']);self.assertGreater(r['panels'][0]['display_size'][0],80)
    def test_sha_mismatch(self):
        self.spec['panels'][0]['source_sha256']='0'*64
        with self.assertRaises(ValueError):render_document(self.spec,self.root)
    def test_opaque_display_keeps_original_alpha(self):
        self.spec['panels'][0].update(display_opaque=True,monochrome=True)
        r=export(self.spec,self.root,Path('opaque'),True)
        self.assertTrue(r['verification']['original_pixel_hashes_match'])
        self.assertTrue(r['panels'][0]['display_opaque'])
    def test_singular_and_size(self):
        im=Image.open(self.root/'original.png').convert('RGBA')
        with self.assertRaises(ValueError):full_affine(im,[0,0,10,10],[1,1,0,1,1,0])
        with self.assertRaises(ValueError):full_affine(im,[0,0,10,10],[.0001,0,0,0,.0001,0])
    def test_overwrite_protection(self):
        export(self.spec,self.root,Path('test'))
        with self.assertRaises(FileExistsError):export(self.spec,self.root,Path('test'))
        with self.assertRaises(ValueError):export(self.spec,self.root,Path('../outside'))
    def test_original_cannot_be_output(self):
        with self.assertRaises(ValueError):export(self.spec,self.root,Path('original'),overwrite=True)

    def actual_input(self):
        page = self.root / "original.png"
        record = dict(schema_version=1, page=9, image="original.png", size=[80,60],
                      sha256=hashlib.sha256(page.read_bytes()).hexdigest(),
                      panels=[dict(order=3, polygon=[[0,0],[40,0],[0,60]]),
                              dict(order=1, polygon=[[40,0],[80,0],[80,40],[40,40]])])
        (self.root/"review.json").write_text(json.dumps(record), encoding="utf-8")
        return dict(schema_version=1, actual="review.json")

    def test_actual_preview_keeps_unrecorded_area_and_rejects_stale_image(self):
        spec = self.actual_input()
        preview, psd, report = render_document(spec, self.root)
        with Image.open(self.root/"original.png") as source:
            expected = Image.alpha_composite(Image.new("RGBA", source.size, "white"), source)
        self.assertEqual(preview.tobytes(), expected.convert("RGB").tobytes())
        self.assertIsNone(psd)
        self.assertEqual(report["page"]["number"], 9)
        self.assertEqual([p["order"] for p in report["panels"]], [1, 3, None])
        for name in ("review", "original"):
            with self.assertRaises(ValueError):
                export(spec, self.root, Path(name), overwrite=True)
        with self.assertRaises(ValueError):
            render_document(dict(spec, panels=[]), self.root)
        shutil.copyfile(self.root/"edited.png", self.root/"original.png")
        with self.assertRaisesRegex(ValueError, "SHA-256"):
            render_document(spec, self.root)

    def test_actual_psd_reuses_masks_and_one_original(self):
        from psd_tools import PSDImage
        from actual_panels import panel_mask
        report = export(self.actual_input(), self.root, Path("split"), True)
        self.assertTrue(report["verification"]["passed"])
        layers = {layer.name:layer for layer in PSDImage.open(self.root/"split.psd").descendants()}
        self.assertEqual(len(layers["元画像（未加工・非表示）"]), 1)
        for entry in report["panels"][:2]:
            expected = panel_mask((80,60), entry["polygon"])
            self.assertEqual(layers[entry["layer_name"]].mask.topil().tobytes(), expected.tobytes())

if __name__=='__main__':unittest.main()
