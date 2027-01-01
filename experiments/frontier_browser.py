"""Exercise the packaged replay in the CI runner's installed Chrome."""
from pathlib import Path
from tempfile import TemporaryDirectory
import subprocess

checks = """
<script>
const ensure = ok => {if(!ok) throw Error('replay check failed')};
ensure(document.querySelectorAll('#grid button').length===144);
ensure($('seek').max==='128');
$('seek').value=64;
$('seek').dispatchEvent(new Event('input'));
ensure($('time').textContent==='t 2048 / 4096');
for(const option of $('layer').options){
  $('layer').value=option.value;
  $('layer').dispatchEvent(new Event('change'));
  $('grid').children[34].click();
  ensure($('detail').textContent.startsWith('Patch 34 '));
}
$('play').click();
setTimeout(()=>{
  $('play').click();
  ensure(+$('seek').value>64);
  ensure(document.documentElement.scrollWidth<=window.innerWidth);
  document.body.setAttribute('data-passed','yes');
},900);
</script>
"""
with TemporaryDirectory() as tmp:
    page=Path(tmp)/"test.html"
    page.write_text(Path("observatory.html").read_text().replace("</html>",checks+"</html>"))
    for width in (1100,390):
        result=subprocess.check_output(["google-chrome","--headless","--disable-gpu",
                "--no-sandbox","--no-first-run","--user-data-dir="+tmp+"/profile",
                "--virtual-time-budget=2000","--window-size=%d,920"%width,
                "--dump-dom",page.as_uri()],text=True,timeout=45)
        assert '<body data-passed="yes">' in result
