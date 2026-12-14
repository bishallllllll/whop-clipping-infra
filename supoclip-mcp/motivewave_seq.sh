#!/bin/bash
cd ~/workspace/whop-clipping || exit 1
LOG=~/workspace/supoclip-mcp/motivewave_seq.log
: > "$LOG"
upload() {
  local file="$1" title="$2" desc="$3" tags="$4" campaign="$5"
  local out vid code
  out=$(python3 yt_upload.py --file "$file" --channel motivewave --title "$title" \
        --description "$desc" --tags "$tags" --campaign "$campaign" --window-minutes 30 2>&1 | tail -3)
  echo "[$(TZ='Asia/Kolkata' date '+%H:%M IST')] $file -> $out" >> "$LOG"
  vid=$(echo "$out" | grep -oP 'videoId=\K\S+')
  if [ -n "$vid" ]; then
    code=$(curl -s -o /dev/null -w '%{http_code}' "https://www.youtube.com/oembed?url=https://www.youtube.com/watch?v=$vid&format=json")
    echo "  oembed[$vid]=$code" >> "$LOG"
    /opt/hatch/bin/hatch_gws_cli drive +upload "$file" --parent 1J5h8qrNt1blHTkRT4UlG2hAT8-ZEgj3P >/dev/null 2>&1
    echo "  drive-backup attempted" >> "$LOG"
  fi
}
upload "motivewave/clips-juvon2/juvon2-isacrifice.mp4" \
"You Can't Name One Successful Person Who Didn't Sacrifice" \
"You can not name one successful person who didn't have to sacrifice or go through hardships. Not one. Everybody wants what Juvon has — nobody wants to pay what he paid. The sacrifice is the price of admission.

Follow @cantfindjuvon for more.

#sacrifice #mindset #discipline #motivation #success" \
"juvon,sacrifice,success,mindset,discipline,motivation" \
"juvon"
sleep 1860
upload "motivewave/clips-juvon2/juvon2-jbelieve.mp4" \
"Believe in Yourself When Nobody Else Believes in Your Dream" \
"If you don't believe in yourself, who else will? Nobody believed in Juvon's dream but him — so while they were making money the normal way, he kept going. Bet on yourself first, or nobody else ever will.

Follow @cantfindjuvon for more.

#believeinyourself #mindset #motivation #discipline #dreams" \
"juvon,believe in yourself,mindset,motivation,discipline,dreams" \
"juvon"
sleep 1860
upload "founder-codex/clips-oct22/kyle-dumbfriendly.mp4" \
"He Only Sells Products Too Simple to Need a Manual" \
"Kyle Kirshner's product filter sounds like a joke until you hear the logic: if a customer needs a manual to use it, they will blame the product when they can't figure it out — and the one-star review lands on you. His backpack coolers need no instructions. No instructions, no user-error rage, no returns spiral. Sell the product that's too simple to fail.

Check out Kyle's 1:1 Coaching Program

#AmazonFBA #ecommerce #productselection #seller" \
"kyle kirshner,amazon fba,product selection,ecommerce,seller tips,private label" \
"kyle-kirshner"
sleep 1860
upload "founder-codex/clips-oct22/kyle-laundromats.mp4" \
"He's Buying Laundromats With His Amazon Money" \
"Most Amazon sellers reinvest everything back into inventory. Kyle Kirshner is doing the opposite: he's been putting offers in on laundromats and car washes — old-school, absentee-owner businesses. His pitch: put your online money into physical assets. He's automating the Amazon side and transitioning to the investing side, where the money works while he doesn't.

Check out Kyle's 1:1 Coaching Program

#AmazonFBA #investing #laundromat #passiveincome #ecommerce" \
"kyle kirshner,amazon fba,investing,laundromat,car wash,absentee business" \
"kyle-kirshner"
sleep 1860
upload "founder-codex/clips-oct22/kyle2-speakerflop.mp4" \
"His First Product Flopped Because It Spoke Chinese" \
"Kyle Kirshner's first-ever product was a Bluetooth speaker — and he skipped the testing phase because he got too excited. Customers turned it on and the pairing voice started speaking Chinese. It worked fine. Nobody could use it. That's the whole lesson: the product didn't fail, the due diligence did. Now every product he sells gets beaten up by his own team before it ever lists.

Check out Kyle's 1:1 Coaching Program

#AmazonFBA #ecommerce #producttesting #seller #fail" \
"kyle kirshner,amazon fba,bluetooth speaker,product testing,ecommerce,seller mistakes" \
"kyle-kirshner"
sleep 1860
upload "founder-codex/clips-oct22/kyle2-dropship.mp4" \
"His Clients Lost \$50K Dropshipping Businesses Overnight" \
"Amazon hates dropshipping, and Kyle Kirshner has watched it end people: clients who spent \$50K building dropshipping businesses, shut down. People who lost their retirement on it. His rule is simple — Amazon wants your inventory in their fulfillment centers, not a Walmart box shipped to an Amazon customer. Build a real brand or don't build at all.

Check out Kyle's 1:1 Coaching Program

#AmazonFBA #dropshipping #ecommerce #seller #privatelabel" \
"kyle kirshner,amazon fba,dropshipping,ecommerce,seller,private label" \
"kyle-kirshner"
echo "SEQUENCE_DONE $(TZ='Asia/Kolkata' date '+%H:%M IST')" >> "$LOG"
