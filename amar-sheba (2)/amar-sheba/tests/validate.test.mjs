import test from "node:test";
import assert from "node:assert/strict";
import { UI } from "../src/i18n/strings.js";
import { PASSWORD_MIN, validateName, validateEmail, validatePassword } from "../src/utils/validate.js";
import { formatDate } from "../src/utils/lang.js";

test("name", () => {
  assert.equal(validateName("  "), "errNameRequired");
  assert.equal(validateName("Rina"), null);
});

test("email", () => {
  assert.equal(validateEmail(""), "errEmailRequired");
  assert.equal(validateEmail("rina@"), "errEmailInvalid");
  assert.equal(validateEmail("a b@c.com"), "errEmailInvalid");
  assert.equal(validateEmail(" rina@example.com "), null);
});

test("password needs 10+ characters", () => {
  assert.equal(PASSWORD_MIN, 10);
  assert.equal(validatePassword("123456789"), "errPasswordShort");
  assert.equal(validatePassword("1234567890"), null);
  assert.equal(validatePassword(""), "errPasswordShort");
  assert.equal(validatePassword(undefined), "errPasswordShort");
});

test("password messages exist in bn and en and say 10", () => {
  for (const k of ["errPasswordShort", "passwordHint"]) {
    assert.equal(UI[k].length, 2);
    assert.match(UI[k][0], /১০/, k + " bn");
    assert.match(UI[k][1], /\b10\b/, k + " en");
    assert.doesNotMatch(UI[k].join(" "), /৮|\b8\b/, k);
  }
});

test("formatDate reads YYYY-MM-DD as a local calendar date", () => {
  assert.equal(formatDate("2026-10-02", "en"), "2 October 2026");
  assert.match(formatDate("2026-10-02", "bn"), /২০২৬/);
  assert.equal(formatDate("", "en"), "");
  assert.equal(formatDate("garbage", "en"), "");
});
