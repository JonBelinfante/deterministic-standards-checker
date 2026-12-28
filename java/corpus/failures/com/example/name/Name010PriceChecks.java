// java-kind: test
// A test class whose name does not end in Test, Tests or IT.

package com.example.name;

import java.util.Locale;
import org.junit.jupiter.api.Test;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

final class Name010PriceChecks {

  @Test
  void formatsAPriceWithTwoDecimals() {
    assertEquals("12.50", String.format("%.2f", 12.5));
  }

  @Test
  void anEmptyLabelIsBlank() {
    assertTrue("".isBlank());
  }

  @Test
  void upperCaseLabelsMatchTheCatalogue() {
    assertEquals("TEA", "tea".toUpperCase(Locale.ROOT));
  }
}
