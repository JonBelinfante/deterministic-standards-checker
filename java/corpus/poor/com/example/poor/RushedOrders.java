// java-kind: library
// A library that loads orders from lines of text, written in a hurry.

package com.example.poor;

import java.util.ArrayList;
import java.util.List;
import java.util.Map;

/**
 * Reads the quantities and prices of orders.
 */
public final class RushedOrders {

  /**
   * Parses the quantity of each line.
   *
   * @param lines the lines, each with a name and a quantity separated by a comma
   * @return the quantities, in the order of the lines
   */
  public ArrayList<Integer> quantities(List<String> lines) {
    ArrayList<Integer> result = new ArrayList<>();
    for (String line : lines) {
      String[] parts = line.split(",");
      if (parts.length < 2)
        continue;
      try {
        result.add(Integer.parseInt(parts[1].trim()));
      } catch (NumberFormatException e) {
      }
    }
    return result;
  }

  /**
   * Prices a quantity, with a discount for a large one.
   *
   * @param price the price of one item
   * @param quantity the number of items
   * @return the price of all the items
   */
  public int priceWithDiscount(int price, int quantity) {
    if (quantity > 10) {
      return price * quantity * 90 / 100;
    }
    return price * quantity;
  }
}
