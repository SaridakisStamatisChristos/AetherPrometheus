from pathlib import Path
from tempfile import TemporaryDirectory
import subprocess

checks = """
<script>
const ensure=ok=>{if(!ok)throw Error('museum test failed')};
ensure($('map').children.length===144);
ensure($('title').textContent==='Tool #613');
ensure($('score').textContent==='10 / 15');
$('world').selectedIndex=1;
$('world').dispatchEvent(new Event('change'));
ensure($('title').textContent==='Tool #651' && $('truth').children.length===15);
ensure($('score').textContent==='14 / 15');
$('path').children[1].click();
ensure($('title').textContent==='Tool #22' && $('info').textContent.includes('86.6'));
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
    page.write_text(Path("museum.html").read_text().replace("</body>",checks+"</body>"))
    for width in (1100,390):
        result=subprocess.check_output(["google-chrome","--headless","--disable-gpu",
                "--no-sandbox","--no-first-run","--user-data-dir="+tmp+"/profile",
                "--virtual-time-budget=2000","--window-size=%d,920"%width,
                "--dump-dom",page.as_uri()],text=True,timeout=45)
        assert '<body data-passed="yes">' in result
