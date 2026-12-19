package util

import "strings"

// commonPasswords are frequent leaked passwords of 10 or more characters
// (shorter ones already fail the length rule). Compared lower-case.
var commonPasswords = map[string]bool{}

func init() {
	for _, p := range strings.Fields(`
		0000000000 0123456789 0987654321 1111111111 1122334455 1212121212
		1234512345 1234567890 12345678910 123456789a 123456789q 1234567890a
		1234qwerty 123qweasdzxc 1q2w3e4r5t 1q2w3e4r5t6y 1qaz2wsx3edc 2222222222
		5555555555 6666666666 7777777777 8888888888 9876543210 9999999999
		a123456789 aaaaaaaaaa abc1234567 abcd123456 abcdefghij admin12345
		administrator asdfghjkl1 asdfghjkl; azertyuiop bangladesh bangladesh1
		bangladesh123 basketball changeme123 football1 football123 iloveyou12
		iloveyou123 letmein123 liverpool1 manchester mustang123 passw0rd123
		password12 password123 password1234 password12345 p@ssw0rd123 p@ssword123
		qazwsxedc1 qazwsxedcrfv qwer123456 qwerty1234 qwerty12345 qwerty123456
		qwertyuiop qwertyuiop1 qwertyuiop123 starwars12 sunshine12 superman12
		trustno1234 welcome123 welcome1234 zaq12wsxcde zxcvbnm123 zxcvbnmasdf
		amarsheba123 amar_sheba amarsheba12345
	`) {
		commonPasswords[p] = true
	}
}

// IsCommonPassword reports a well-known password, or one made of a single
// repeated character.
func IsCommonPassword(password string) bool {
	p := strings.ToLower(password)
	if commonPasswords[p] {
		return true
	}
	runes := []rune(p)
	if len(runes) == 0 {
		return false
	}
	for _, r := range runes[1:] {
		if r != runes[0] {
			return false
		}
	}
	return true
}
