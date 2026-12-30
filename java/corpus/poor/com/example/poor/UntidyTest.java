// java-kind: test
// Tests of a price list, kept in a rush and never tidied.

package com.example.poor;

import java.util.List;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

final class UntidyTest {

  @Test
  void checksThePrice() {
    List<String> prices = List.of("1.50", "2.50");
    // assertEquals("2.50", prices.get(1));
    String message = "The price of the first item in the list was not formatted with two decimal places as expected";
    // TODO check the second price
    boolean empty = prices.isEmpty();
    if (empty == false)
      assertEquals("1.50", prices.get(0), message);
  }

  @Test
  void parsesThePrice() {
    try {
	assertEquals(150, Integer.parseInt("150"));
    } catch (NumberFormatException e) {
      e.printStackTrace();
    }
  }
}
