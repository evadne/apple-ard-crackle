#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
mkdir -p .build
chrome=${CHROME:-"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"}
{
    sed '$d' index.html
    cat <<'HTML'
<script>
for(const k of ['start','early','late','clean-start']){
  selector.value=k;change();
  if(k==='clean-start' && (!get('short').disabled || !get('note').textContent.includes('No peak')))throw Error('control');
  slider.value=slider.max;slider.oninput();
  if(!get('next').disabled)throw Error('end');
  get('prev').click();if(get('next').disabled)throw Error('prev');
  if(k!=='clean-start'){get('short').click();if(!get('note').textContent.includes('Peak at sample'))throw Error('short');}
}
selector.value='start';change();
if(!get('selected').textContent.includes('61115'))throw Error('startup');
if(document.body.scrollWidth>window.innerWidth)throw Error('overflow');
document.body.dataset.result='passed';
</script></html>
HTML
} > .build/test.html
for size in 390,844 1140,1500; do
    "$chrome" --headless --disable-background-networking --disable-sync --disable-extensions \
        --no-first-run --user-data-dir="$PWD/.build/site-check" --window-size="$size" \
        --dump-dom "file://$PWD/.build/test.html" > .build/test-dom.html 2>.build/test-page.log
    grep -q '<body data-result="passed">' .build/test-dom.html
    echo "Passed $size"
done
