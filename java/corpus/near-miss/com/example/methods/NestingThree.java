// java-kind: library
// A library whose method nests three statements deep, and an else-if chain adds no level.

package com.example.methods;

import java.util.List;

/**
 * Scores the cells of a table against a wanted text.
 */
public final class NestingThree {

  private static final int MAX_CELL_LENGTH = 20;

  /**
   * Scores each cell: a match is worth two, a blank costs one, a long cell costs two.
   *
   * @param rows the rows of the table
   * @param wanted the text a cell should match
   * @return the sum of the scores of all cells
   */
  public int scoreCells(List<List<String>> rows, String wanted) {
    int total = 0;
    for (List<String> row : rows) {
      for (String cell : row) {
        if (cell.equals(wanted)) {
          total += 2;
        } else if (cell.isBlank()) {
          total -= 1;
        } else if (cell.length() > MAX_CELL_LENGTH) {
          total -= 2;
        } else {
          total += 1;
        }
      }
    }
    return total;
  }
}
