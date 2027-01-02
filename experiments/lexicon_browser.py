from pathlib import Path
from tempfile import TemporaryDirectory
import subprocess

checks = """
<script>
const ensure=ok=>{if(!ok)throw Error('atlas test failed')};
ensure($('map').children.length===16);
$("scenario").selectedIndex=1;
$("scenario").dispatchEvent(new Event("change"));
ensure($("clock").textContent==="Time 2048");
$("map").children[11].click();
ensure($("detail").textContent.includes("Signal 11"));
$("play").click();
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
    page.write_text(Path("signal-atlas.html").read_text().replace("</body>",checks+"</body>"))
    for width in (1100,390):
        result=subprocess.check_output(["google-chrome","--headless","--disable-gpu",
                "--no-sandbox","--no-first-run","--user-data-dir="+tmp+"/profile",
                "--virtual-time-budget=2000","--window-size=%d,920"%width,
                "--dump-dom",page.as_uri()],text=True,timeout=45)
        assert '<body data-passed="yes">' in result
