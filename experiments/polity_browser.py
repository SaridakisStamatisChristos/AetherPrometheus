from pathlib import Path
from tempfile import TemporaryDirectory
import subprocess

checks = """
<script>
const ensure=ok=>{if(!ok)throw Error('atlas test failed')};
ensure($('map').children.length===144);
$("scenario").selectedIndex=2;
$("scenario").dispatchEvent(new Event("change"));
ensure($("stats").querySelector("strong").textContent==="0");
$("map").children[44].click();
ensure($("detail").textContent.includes("Patch 44"));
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
    page.write_text(Path("institution-atlas.html").read_text().replace("</body>",checks+"</body>"))
    for width in (1100,390):
        result=subprocess.check_output(["google-chrome","--headless","--disable-gpu",
                "--no-sandbox","--no-first-run","--user-data-dir="+tmp+"/profile",
                "--virtual-time-budget=2000","--window-size=%d,920"%width,
                "--dump-dom",page.as_uri()],text=True,timeout=45)
        assert '<body data-passed="yes">' in result
