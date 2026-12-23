// java-kind: library
// A library class at the limit of 15 counted method names, beside accessors that are not counted.

package com.example.classes;

/**
 * Prices a parcel by its weight, with a surcharge for fragile goods.
 */
public final class CountedMembers {

  private static final int BASE_CENTS = 300;
  private static final int CENTS_PER_KILO = 40;
  private static final int FRAGILE_CENTS = 150;
  private static final int GRAMS_PER_KILO = 1000;
  private static final int CENTS_PER_UNIT = 100;
  private static final int PERCENT = 100;

  private int grams;
  private boolean fragile;

  /** The details of one parcel. */
  record Parcel(
      int grams, int length, int width, int height, boolean fragile, String sender,
      String receiver, String street, String town, String code, String note) {}

  /** Prices a parcel. */
  interface Pricer {
    int calculateTotalCents(Parcel parcel);
  }

  int getGrams() {
    return grams;
  }

  void setGrams(int grams) {
    this.grams = grams;
  }

  boolean isFragile() {
    return fragile;
  }

  void setFragile(boolean fragile) {
    this.fragile = fragile;
  }

  int calculateWeightCents() {
    return grams / GRAMS_PER_KILO * CENTS_PER_KILO;
  }

  int calculateFragileCents() {
    return fragile ? FRAGILE_CENTS : 0;
  }

  int calculateTotalCents() {
    return BASE_CENTS + calculateWeightCents() + calculateFragileCents();
  }

  int applyDiscount(int cents, int percent) {
    return cents - cents * percent / PERCENT;
  }

  int roundCents(int cents) {
    return cents / CENTS_PER_UNIT * CENTS_PER_UNIT;
  }

  String formatPrice(int cents) {
    return String.format("%d.%02d", cents / CENTS_PER_UNIT, cents % CENTS_PER_UNIT);
  }

  String describeParcel() {
    return grams + " g, " + (fragile ? "fragile" : "sturdy");
  }

  void resetParcel() {
    grams = 0;
    fragile = false;
  }

  void copyFrom(CountedMembers other) {
    grams = other.grams;
    fragile = other.fragile;
  }

  boolean hasWeight() {
    return grams > 0;
  }

  void addGrams(int more) {
    grams += more;
  }

  void markFragile() {
    fragile = true;
  }

  void clearFragile() {
    fragile = false;
  }

  int estimateDays() {
    return fragile ? 2 : 1;
  }

  int compareCost(CountedMembers other) {
    return Integer.compare(calculateTotalCents(), other.calculateTotalCents());
  }
}
