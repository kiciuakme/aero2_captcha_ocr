#!/bin/bash
# sed -E "s|\r||" comm.sh > comm_.sh

## consts


## setup
cd ${0%/*}
mkdir -p cache true_samples_named true_samples_unnamed
set -x
termux-wake-lock
python rock4.py ./cache/captcha.jpg 2137 &
sleep 3

## timing
loop_ets=$(( $(($1)) * 3600 + $(date +%s) ))
relief_s=0

while
	## get cache
	curl -X GET --cookie-jar ./cache/cookies.txt http://bdi.free.aero2.net.pl:8080/ > ./cache/intro.html
	grep 'Kliknij tutaj' ./cache/intro.html
	## get form
	sleep 0 #opt
	curl -q -X POST -b ./cache/cookies.txt --form viewForm='true' http://bdi.free.aero2.net.pl:8080/ > ./cache/captcha.html
	fail_ctr=0

	while
		grep getCaptcha ./cache/captcha.html
		captcha_path=$(grep getCaptcha ./cache/captcha.html | sed -E "s|.*<img src='([^']*)' id='captcha'>.*|\1|")
		session_id=$(grep getCaptcha ./cache/captcha.html | sed -E "s|.*PHPSESSID=([a-zA-Z0-9]+)([^a-zA-Z0-9].*)|\1|")
		wget -O ./cache/captcha.jpg http://bdi.free.aero2.net.pl:8080/${captcha_path}
		echo $( convert -negate ./cache/captcha.jpg - | img2sixel --width=1000 --quality=low - )

		## get code
		# wslview ./cache/captcha.jpg
		# read captcha_code
		#captcha_code=$(python3 cock4.py ./cache/captcha.jpg | tail -n 1)
		captcha_code=$(curl localhost:2137)
		echo $captcha_code
		#mv ./cache/captcha.jpg ./true_samples/
		## send code
		sleep 0 #opt
		curl -q -X POST -b ./cache/cookies.txt --form viewForm=true --form PHPSESSID=$session_id --form captcha=$captcha_code http://bdi.free.aero2.net.pl:8080/ > ./cache/succ.html
		
		# grep 'Odpowiedź prawidłowa' ./cache/succ.html
		respdet=$(grep 'Niepoprawna odpowiedź' ./cache/succ.html | xargs)
		echo $respdet
		[[ $respdet ]]
	do 
		fail_ctr=$(( $fail_ctr +1 ))
		echo FAILURES: $fail_ctr
		mv ./cache/succ.html ./cache/captcha.html
		mv ./cache/captcha.jpg ./true_samples_unnamed/_${captcha_code}_$(date +%Y%m%d%H%M%S%N).${session_id}.jpg
	done

	respdet=$(grep 'Odpowiedź prawidłowa' ./cache/succ.html) 
	echo $respdet
	relief_bts=$(date +%s)
	if [[ $respdet ]]; then 
		mv ./cache/captcha.jpg ./true_samples_named/${captcha_code}.${session_id}.jpg
		relief_s=3600
		echo Sleep until $(date --date="$relief_s seconds")
		relief_bts=$(date --date="$relief_s seconds" +%s)
	fi

	while
		[[ $(( $(date +%s) - $relief_bts )) -lt -1 ]] || ping -c3 '8.8.8.8'
	do 
		sleep 5
	done

	[[ $(date +%s) -lt $loop_ets ]]
do :
done
