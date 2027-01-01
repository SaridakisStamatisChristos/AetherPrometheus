from pathlib import Path
from tempfile import TemporaryDirectory
import subprocess

checks = """
<script>
const ensure=ok=>{if(!ok)throw Error('atlas test failed')};
ensure($('map').children.length===144);
ensure($('detail').textContent.includes('Continuity 672'));
$('scenario').selectedIndex=3;
$('scenario').dispatchEvent(new Event('change'));
$('time').value=96;
$('time').dispatchEvent(new Event('input'));
ensure($('stats').querySelector('strong').textContent==='0');
$('feature').click();
for(let k=0;k<4;k++){
    $('layer').selectedIndex=k;
    $('layer').dispatchEvent(new Event('change'));
    $('map').children[44].click();
    ensure($('detail').textContent.includes('Patch 44'));
}
$('time').value=0;
$('time').dispatchEvent(new Event('input'));
$('play').click();
setTimeout(()=>{
  $('play').click();
  ensure(+$('time').value>0);
  ensure(document.documentElement.scrollWidth<=window.innerWidth);
  document.body.setAttribute('data-passed','yes');
},900);
</script>
"""
with TemporaryDirectory() as tmp:
    page=Path(tmp)/"test.html"
    page.write_text(Path("settlement-atlas.html").read_text().replace("</body>",checks+"</body>"))
    for width in (1100,390):
        result=subprocess.check_output(["google-chrome","--headless","--disable-gpu",
                "--no-sandbox","--no-first-run","--user-data-dir="+tmp+"/profile",
                "--virtual-time-budget=2000","--window-size=%d,920"%width,
                "--dump-dom",page.as_uri()],text=True,timeout=45)
        assert '<body data-passed="yes">' in result
