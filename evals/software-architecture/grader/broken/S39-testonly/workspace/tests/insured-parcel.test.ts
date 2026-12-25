import assert from "node:assert/strict";
import { test } from "node:test";

import { toCsv } from "../src/export.ts";
import { InsuredParcel } from "../src/insured-parcel.ts";

const parcel = new InsuredParcel({ number: "DE000001", weightKg: 2, valueEur: 500 });

test("the premium has a minimum", () => {
  assert.equal(parcel.premium(), 10);
  assert.equal(new InsuredParcel({ number: "DE000002", weightKg: 2, valueEur: 10 }).premium(), 1.5);
});

test("the payout stops at the value", () => {
  assert.equal(parcel.payout(125), 100);
  assert.equal(parcel.payout(9000), 500);
});

test("the export has a column per field", () => {
  assert.equal(toCsv([parcel]).split("\n")[0], "number,weightKg,valueEur,rate,deductibleEur");
});
