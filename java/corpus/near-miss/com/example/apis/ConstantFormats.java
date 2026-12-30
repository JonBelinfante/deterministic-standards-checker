// java-kind: library
// A library whose formats are joined from literals and constants, and never from a value.

package com.example.apis;

import java.util.Locale;

/**
 * Formats the lines of a price list.
 */
public final class ConstantFormats {

  private static final String ITEM_COLUMN = "%-20s";
  private static final String PRICE_COLUMN = "%8.2f";

  /**
   * Formats one line of the list.
   *
   * @param item the name of the item
   * @param price the price of the item
   * @return the line, in two columns
   */
  public static String formatLine(String item, double price) {
    return String.format(Locale.ROOT, ITEM_COLUMN + " | " + PRICE_COLUMN, item, price);
  }

  /**
   * Formats the place of an item in the shop.
   *
   * @param shelf the name of the shelf
   * @param item the name of the item
   * @return the shelf and the item, in brackets
   */
  public static String formatPlace(String shelf, String item) {
    return String.format("[%s]", shelf + "/" + item);
  }

  /**
   * Describes an item that has run out.
   *
   * @param item the name of the item
   * @param weeks the number of weeks until it is back
   * @return a sentence for the customer
   */
  public static String describeShortage(String item, int weeks) {
    return ("We are sorry, but %s is out of stock at the moment. "
        + "We expect more of it in %d weeks.").formatted(item, weeks);
  }
}
