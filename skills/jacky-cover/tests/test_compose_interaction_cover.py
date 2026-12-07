import importlib.util
import json
from pathlib import Path
import shutil
import tempfile
import unittest
from PIL import Image,ImageChops,ImageDraw

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('cover',ROOT/'scripts/compose_interaction_cover.py')
c=importlib.util.module_from_spec(spec);spec.loader.exec_module(c)

class CoverTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.root=Path(self.tmp.name)
        im=Image.new('RGBA',(300,400))
        ImageDraw.Draw(im).rectangle((80,50,220,350),fill=(255,255,255,255))
        self.scene=self.root/'scene.png';im.save(self.scene)
        self.text={'lines':[{'text':'如何用GrokBot'},{'text':'搭建自媒体军团','emphasis':'自媒体军团'}]}
    def tearDown(self):self.tmp.cleanup()
    def test_actual_mask_black_values_and_continuity(self):
        p,base,mask,_=c.load_template()
        self.assertEqual(mask.size,(1080,1440))
        self.assertEqual([mask.getpixel((540,round(y*1439)))[3] for y in [0,.38,.50,.60,.68,.77,.9,.94,1]],[0,0,9,64,128,196,240,240,240])
        vals=[mask.getpixel((540,y))[3] for y in range(1440)]
        self.assertTrue(all(0<=b-a<=2 for a,b in zip(vals,vals[1:])))
        self.assertTrue(all(ch.getextrema()==(0,0) for ch in mask.split()[:3]))
    def test_render_really_applies_mask(self):
        im,report,layers=c.render(self.scene,self.text)
        # These pixels have no foreground or text; exact alpha compositing is observable.
        for pt in [(5,720),(5,1079),(5,1439)]:
            source=layers['background.png'].getpixel(pt)
            alpha=layers['black-mask.png'].getpixel(pt)[3]
            expected=tuple(round(ch*(255-alpha)/255) for ch in source[:3])
            self.assertEqual(im.getpixel(pt)[:3],expected)
        self.assertEqual(report['alpha_8bit_samples'],[0,0,9,64,128,196,240,240,240])
    def test_repeated_render_deterministic_and_title_only_change(self):
        first,_,l1=c.render(self.scene,self.text)
        same,_,_=c.render(self.scene,self.text)
        self.assertEqual(c.png(first),c.png(same))
        alternate={'lines':[{'text':'如何用GrokBot'},{'text':'搭建内容团队','emphasis':'内容团队'}]}
        changed,_,l2=c.render(self.scene,alternate)
        diff=ImageChops.difference(first.convert('RGB'),changed.convert('RGB'))
        union=ImageChops.lighter(l1['text.png'].getchannel('A'),l2['text.png'].getchannel('A'))
        outside=union.point(lambda v:255 if v==0 else 0)
        self.assertIsNone(ImageChops.multiply(diff,Image.merge('RGB',(outside,)*3)).getbbox())
        self.assertIsNotNone(diff.getbbox())
    def test_white_subject_stays_opaque_and_no_crop(self):
        _,report,layers=c.render(self.scene,self.text)
        scene=layers['foreground.png'];box=scene.getchannel('A').getbbox()
        self.assertEqual(scene.getpixel(((box[0]+box[2])//2,(box[1]+box[3])//2)),(255,255,255,255))
        self.assertGreaterEqual(box[0],54);self.assertLessEqual(box[2],1026)
        self.assertEqual(report['scene']['source_alpha_bbox'],[80,50,221,351])
    def test_opaque_background_and_fake_transparency_rejected(self):
        for mode in ['RGB','RGBA']:
            with self.subTest(mode=mode):
                p=self.root/f'{mode}.png';Image.new(mode,(300,400),'white').save(p)
                with self.assertRaisesRegex(ValueError,'alpha|transparent'):c.render(p,self.text)
    def test_missing_or_wrong_font_rejected(self):
        with self.assertRaisesRegex(ValueError,'Missing real font'):c.render(self.scene,self.text,font=self.root/'missing.ttf')
        wrong=Path.home()/'Library/Fonts/LXGWWenKai-Regular.ttf'
        if wrong.exists():
            with self.assertRaisesRegex(ValueError,'Font identity mismatch'):c.render(self.scene,self.text,font=wrong)
    def test_text_errors_and_overflow_rejected(self):
        for text in [{'lines':[{'text':'一行'}]}, {'lines':[{'text':'重复重复','emphasis':'重复'},{'text':'第二行'}]}, {'lines':[{'text':'过长'*100},{'text':'第二行'}]}]:
            with self.subTest(text=text):
                with self.assertRaises(ValueError):c.render(self.scene,text)
    def test_note_collision_rejected(self):
        text=dict(self.text,note={'text':'不能遮人','xy':[.49,.20],'size':30})
        with self.assertRaisesRegex(ValueError,'overlaps foreground'):c.render(self.scene,text)
    def test_template_tampering_or_double_shading_rejected(self):
        root=self.root/'skill'
        shutil.copytree(ROOT/'references',root/'references')
        shutil.copytree(ROOT/'assets',root/'assets')
        base=Image.open(root/c.BASE).convert('RGBA');mask=Image.open(root/c.MASK).convert('RGBA')
        Image.alpha_composite(base,mask).save(root/c.BASE)
        with self.assertRaisesRegex(ValueError,'asset/hash mismatch'):c.load_template(root)
    def test_reference_plate_and_clear_upper_subject(self):
        p,base,mask,_=c.load_template()
        self.assertEqual(c.digest((ROOT/c.BASE).read_bytes()),p['background']['sha256'])
        upper_right=base.getpixel((1048,144));upper_left=base.getpixel((32,144))
        middle_left=base.getpixel((32,720));middle_center=base.getpixel((540,720))
        self.assertGreater(upper_right[2]-upper_right[0],35)
        self.assertGreater(upper_left[0],upper_right[0]+40)
        self.assertGreater(middle_left[2]-middle_left[0],15)
        self.assertGreater(middle_center[0],middle_left[0]+15)
        self.assertEqual(mask.getpixel((700,500))[3],0)
        self.assertLess(mask.getpixel((700,850))[3],80)
        self.assertGreater(mask.getpixel((700,1150))[3],195)
    def test_lower_cutoff_dissolves_without_repainting_rgb(self):
        p,_=c.profile();scene,info=c.place_scene(self.scene,p)
        y0,y1=info['bottom_dissolve_y'];x=540
        self.assertEqual(scene.getpixel((x,y0))[3],255)
        self.assertEqual(scene.getpixel((x,y1-1))[3],0)
        self.assertEqual(scene.getpixel((x,(y0+y1)//2))[:3],(255,255,255))
        self.assertGreater(scene.getpixel((x,(y0+y1)//2))[3],0)
    def test_explicit_line_breaks_and_independent_size(self):
        content={'lines':[{'text':'如何发挥','size':160},{'text':'Grok Bot最强实力','emphasis':'最强实力'}]}
        _,report,layers=c.render(self.scene,content)
        self.assertEqual([r['text'] for r in report['title_runs']],['如何发挥','Grok Bot最强实力'])
        self.assertEqual(report['title_font_sizes'][0],160)
        self.assertGreater(report['title_font_sizes'][0],report['title_font_sizes'][1])
        self.assertEqual(report['title_runs'][1]['emphasis'],'最强实力')
        colors={c for _,c in layers['text.png'].getcolors(1<<24)}
        self.assertIn((255,255,255,255),colors)
        self.assertIn((247,147,0,255),colors)
        with self.assertRaisesRegex(ValueError,'overflows'):
            c.render(self.scene,{'lines':[{'text':'如何发挥'},{'text':'Grok Bot最强实力','size':180}]})
    def test_saved_outputs_and_overwrite_rejected(self):
        im,report,layers=c.render(self.scene,self.text)
        out=self.root/'result.png';rp=self.root/'result.json';ld=self.root/'layers'
        c.save_result(im,report,layers,out,rp,ld)
        with Image.open(out) as saved: self.assertEqual(saved.size,(1080,1440))
        with Image.open(ld/'thumbnail.png') as saved: self.assertEqual(saved.size,(270,360))
        self.assertEqual(json.loads(rp.read_text())['font_family_style'],['Alibaba PuHuiTi','Bold'])
        old=out.read_bytes()
        with self.assertRaisesRegex(ValueError,'exists'):c.save_result(im,report,layers,out,rp)
        self.assertEqual(old,out.read_bytes())
    def test_title_block_centered_lines_left_aligned(self):
        _,report,_=c.render(self.scene,{'lines':[{'text':'一个人'},{'text':'管好一支AI团队','emphasis':'AI团队'}]})
        b1,b2=report['title_boxes'];s1,s2=report['title_font_sizes']
        self.assertLessEqual(abs(b1[0]-b2[0]),12)            # shared left edge (glyph side bearings differ slightly)
        self.assertLessEqual(abs(b2[0]-(1080-b2[2])),12)     # longer line 2 makes the block centered
        self.assertGreater(s1,s2)                            # short line 1 is larger
        self.assertLessEqual(abs((1440-b2[3])-2*b2[0]),14)   # bottom margin = 2x side margin
    def test_note_aligns_with_title_left(self):
        im=Image.new('RGBA',(300,400));d=ImageDraw.Draw(im);d.rectangle((200,150,290,380),fill=(255,255,255,255));d.rectangle((10,330,40,380),fill=(255,255,255,255))
        scene=self.root/'right.png';im.save(scene)
        text=dict(self.text,note={'text':'配置全公开','xy':['title_left',.05],'size':48})
        _,report,_=c.render(scene,text)
        self.assertEqual(report['note']['bbox'][0],min(b[0] for b in report['title_boxes']))
    def test_sticker_edge_rejects_cropped_cutout(self):
        import subprocess,sys
        im=Image.new('RGBA',(300,300));ImageDraw.Draw(im).rectangle((150,40,299,299),fill=(0,0,0,255))
        src=self.root/'cut.png';im.save(src)
        r=subprocess.run([sys.executable,str(ROOT/'scripts/sticker_edge.py'),str(src),str(self.root/'o.png')],capture_output=True,text=True)
        self.assertNotEqual(r.returncode,0);self.assertIn('CROPPED right',r.stderr)
        ok=Image.new('RGBA',(300,300));ImageDraw.Draw(ok).rectangle((80,40,220,299),fill=(0,0,0,255))
        ok.save(src);out=self.root/'ok.png'
        r=subprocess.run([sys.executable,str(ROOT/'scripts/sticker_edge.py'),str(src),str(out)],capture_output=True,text=True)
        self.assertEqual(r.returncode,0,r.stderr)
        with Image.open(out) as e: self.assertEqual(e.getpixel((e.width//2,5))[3],0)

    def test_body_cut_anchors_to_canvas_bottom(self):
        im=Image.new('RGBA',(400,400));ImageDraw.Draw(im).rectangle((150,60,330,399),fill=(20,20,20,255))
        src=self.root/'cut-body.png';im.save(src)
        p,_=c.profile();_,info=c.place_scene(src,p,anchor_cut=False)
        self.assertTrue(info['body_cut_detected']);self.assertFalse(info['body_cut_anchored'])
        _,info=c.place_scene(src,p)
        self.assertTrue(info['body_cut_anchored'])
        self.assertEqual(info['placed_bbox_before_dissolve'][3],round(1440*.8))

    def test_side_bleed_sits_flush_with_cover_edge(self):
        import subprocess,sys
        im=Image.new('RGBA',(400,400));ImageDraw.Draw(im).rectangle((120,60,399,399),fill=(20,20,20,255))
        src=self.root/'bleed.png';im.save(src)
        r=subprocess.run([sys.executable,str(ROOT/'scripts/sticker_edge.py'),str(src),str(self.root/'e.png')],capture_output=True,text=True)
        self.assertIn('CROPPED right',r.stderr)
        out=self.root/'b.png'
        r=subprocess.run([sys.executable,str(ROOT/'scripts/sticker_edge.py'),str(src),str(out),'--bleed','right'],capture_output=True,text=True)
        self.assertEqual(r.returncode,0,r.stderr)
        p,_=c.profile();layer,info=c.place_scene(out,p)
        self.assertEqual(info['bleed_sides'],['right'])
        self.assertEqual(info['placed_bbox_before_dissolve'][2],1080)

    def test_landscape_formats_side_split_dark_and_swappable_sides(self):
        split_2line = {
            'badges': ['9个月 8.6万粉'],
            'lines': [
                {'text': '拆解Oil'},
                {'text': '涨粉魔法', 'emphasis': '涨粉魔法'},
            ],
        }
        split_3line = {
            'badges': ['9个月 8.6万粉'],
            'lines': [
                {'text': '拆解Oil'},
                {'text': '涨粉', 'emphasis': '涨粉'},
                {'text': '魔法', 'emphasis': '魔法'},
            ],
        }
        for fmt, size, text in [
            ('16x9', (1920, 1080), split_2line),
            ('4x3', (1440, 1080), split_2line),
            ('4x3', (1440, 1080), split_3line),
        ]:
            im, report, layers = c.render(self.scene, text, fmt=fmt)
            p, _ = c.profile(fmt=fmt)
            self.assertEqual((im.size, report['format'], report['size']), (size, fmt, list(size)))
            w, h = size
            # Side dark gradient mask is active on the title side, transparent on the paper-blue hero side.
            self.assertIsNotNone(report['side_gradient'])
            self.assertGreater(layers['black-mask.png'].getpixel((10, h // 2))[3], 200)
            self.assertEqual(layers['black-mask.png'].getpixel((w - 10, h // 2))[3], 0)
            # Title stays inside left safe column with white + orange colors and zero foreground collision.
            boxes = report['title_boxes']
            self.assertEqual(len(boxes), len(text['lines']))
            self.assertLessEqual(max(b[2] for b in boxes), round(w * p['title']['right']) + 6)
            colors = {col for _, col in layers['text.png'].getcolors(1 << 24)}
            self.assertIn((255, 255, 255, 255), colors)
            self.assertIn((247, 147, 0, 255), colors)
            self.assertEqual(len(report['badge_boxes']), 1)
            # Foreground sits on the right with uncropped right margin >= 3% and bottom flush.
            box = report['scene']['placed_bbox_before_dissolve']
            self.assertGreaterEqual(box[0], round(w * p['scene_box'][0]))
            self.assertLessEqual(box[2], round(w * p['scene_box'][2]))
            self.assertEqual(box[3], h)

        # Swapping title to the right side mirrors gradient and hero cleanly.
        right_text = dict(split_2line, side='right')
        im_r, rep_r, layers_r = c.render(self.scene, right_text, fmt='4x3')
        self.assertEqual(rep_r['side'], 'right')
        self.assertEqual(layers_r['black-mask.png'].getpixel((10, 540))[3], 0)
        self.assertGreater(layers_r['black-mask.png'].getpixel((1430, 540))[3], 200)
        self.assertLess(rep_r['scene']['placed_bbox_before_dissolve'][2], 1440 // 2 + 120)
        self.assertGreater(rep_r['title_boxes'][0][0], 1440 // 2)

    def test_landscape_16x9_supports_two_lines_and_multiline_note(self):
        short = {'lines': [{'text': '拆解Oil'}, {'text': '涨粉魔法', 'emphasis': '涨粉魔法'}], 'note': {'text': '第一行\n第二行'}}
        im, report, _ = c.render(self.scene, short, fmt='16x9')
        self.assertEqual(len(report['title_boxes']), 2)
        self.assertGreater(report['note']['bbox'][3] - report['note']['bbox'][1], 46 * 2)
        with self.assertRaisesRegex(ValueError, 'Invalid note'):
            c.render(self.scene, dict(short, note={'text': '空行\n \n第三行'}), fmt='16x9')

    def test_sticker_edge_ignores_low_alpha_mist_and_landscape_rejects_bleed(self):
        import subprocess, sys
        # Semi-transparent mist (alpha=80) around solid core should NOT inflate white outline at threshold=160.
        im = Image.new('RGBA', (300, 300), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        d.rectangle((60, 60, 240, 240), fill=(255, 160, 0, 80))   # faint glow mist
        d.rectangle((120, 120, 180, 180), fill=(20, 20, 20, 255)) # real solid core
        src = self.root / 'mist.png'; im.save(src)
        out = self.root / 'mist-edge.png'
        r = subprocess.run([sys.executable, str(ROOT / 'scripts/sticker_edge.py'), str(src), str(out)], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        with Image.open(out) as e:
            # Far inside the alpha=80 mist band (well outside solid core + 14px border), white outline alpha should be 0.
            self.assertEqual(e.getpixel((60 + 42, 60 + 42))[3], 80)

        # Strict uncropped landscape rejects --bleed scenes.
        cut = Image.new('RGBA', (400, 400))
        ImageDraw.Draw(cut).rectangle((120, 60, 399, 399), fill=(20, 20, 20, 255))
        csrc = self.root / 'cut_b.png'; cut.save(csrc)
        cout = self.root / 'cut_b_edge.png'
        subprocess.run([sys.executable, str(ROOT / 'scripts/sticker_edge.py'), str(csrc), str(cout), '--bleed', 'right'], check=True)
        with self.assertRaisesRegex(ValueError, 'Uncropped scene required'):
            c.render(cout, {'lines': [{'text': '拆解Oil'}, {'text': '涨粉魔法'}]}, fmt='16x9')

    def test_storybook_mode_renders_all_formats_with_deep_gradient(self):
        sb_spec = importlib.util.spec_from_file_location('sb', ROOT / 'scripts/compose_storybook_cover.py')
        sb = importlib.util.module_from_spec(sb_spec); sb_spec.loader.exec_module(sb)
        # 1) Opaque card tuck mode
        art = self.root / 'art.png'
        Image.new('RGB', (1200, 800), (42, 68, 66)).save(art)
        cfg = {
            'side': 'left',
            'art_mode': 'tuck_card',
            'art_scale': 0.66,
            'account_name': 'Jacky无限生长',
            'identity': 'AI博主 · 无限生长星球主理人',
            'badges': ['实测精选'],
            'lines': [{'text': '2026最常用'}, {'text': '10个AI神器', 'emphasis': '10个AI神器'}],
        }
        for fmt, expected_size in [('16x9', (1920, 1080)), ('4x3', (1440, 1080)), ('3x4', (1080, 1440))]:
            im, rep = sb.render_storybook(art, cfg, fmt=fmt)
            self.assertEqual(im.size, expected_size)
            self.assertEqual(rep['mode'], 'storybook')
            self.assertEqual(len(rep['title_boxes']), 2)
            if fmt != '3x4':
                self.assertLess(sum(im.getpixel((20, 540))) / 3, 40)

        # 2) Native transparent RGBA R4/v5 watercolor anchor auto-detection + flexible ground color + default gold_v header
        real_anchor = ROOT / 'assets/storybook-refs/anchor-16-top10-skills.webp'
        self.assertTrue(real_anchor.is_file())
        cfg_t = {
            'side': 'left',
            'ground_color': 'ochre',
            'lines': [{'text': '实测2480次'}, {'text': '只留10个Skill', 'emphasis': '只留10个Skill'}],
        }
        im_t, rep_t = sb.render_storybook(real_anchor, cfg_t, fmt='16x9')
        self.assertEqual(im_t.size, (1920, 1080))
        self.assertEqual(rep_t['art_mode'], 'transparent')
        self.assertEqual(rep_t['sky_rgb'], [117, 84, 41])
        self.assertEqual(rep_t['identity'], '')
        self.assertEqual(rep_t['verified_badge'], 'gold_v')
        # Title vertically centered and clearly separated from top header (y0 >= 300 on 1080p)
        self.assertGreaterEqual(rep_t['title_boxes'][0][1], 300)
        self.assertGreaterEqual(len(rep_t['art_transparency_metrics']['edges_with_transparency']), 3)
        self.assertLessEqual(rep_t['art_transparency_metrics']['semi_transparent_ratio'], 0.12)
    def test_unknown_format_rejected_and_portrait_is_default(self):
        with self.assertRaises(ValueError):c.render(self.scene,self.text,fmt='9x16')
        default,report,_=c.render(self.scene,self.text)
        explicit,_,_=c.render(self.scene,self.text,fmt='3x4')
        self.assertEqual((c.png(default),report['format'],default.size),(c.png(explicit),'3x4',(1080,1440)))
    def test_place_screen_fills_magenta_keeps_occluder(self):
        import subprocess,sys
        fg=Image.new('RGBA',(400,400))
        d=ImageDraw.Draw(fg)
        d.polygon([(60,80),(340,60),(330,300),(70,280)],fill=(255,0,255,255))
        d.ellipse((170,150,230,210),fill=(240,240,240,255))  # Yazai standing in front of the screen
        src=self.root/'fg.png';fg.save(src)
        shot=Image.new('RGB',(160,100),(20,90,200));ImageDraw.Draw(shot).rectangle((0,0,79,99),fill=(250,160,0))
        sp=self.root/'shot.png';shot.save(sp);out=self.root/'placed.png'
        r=subprocess.run([sys.executable,str(ROOT/'scripts/place_screen.py'),str(src),str(sp),str(out)],capture_output=True,text=True)
        self.assertEqual(r.returncode,0,r.stderr)
        with Image.open(out) as o:
            self.assertEqual(o.getpixel((200,180))[:3],(240,240,240))   # occluder untouched
            self.assertLess(abs(o.getpixel((110,180))[0]-250),20)        # left half of screenshot
            self.assertLess(abs(o.getpixel((300,180))[2]-200),20)        # right half of screenshot
            self.assertEqual(o.getpixel((10,10))[3],0)                   # transparency kept
        self.assertEqual(json.loads(r.stdout)['magenta_left_px'],0)
        r=subprocess.run([sys.executable,str(ROOT/'scripts/place_screen.py'),str(sp),str(sp),str(self.root/'x.png')],capture_output=True,text=True)
        self.assertNotEqual(r.returncode,0)

if __name__=='__main__':unittest.main()
