// java-kind: library
// A library with resources that are fine: a Scanner in try-with-resources, and a file handle.

package com.example.errors;

import java.io.File;
import java.io.IOException;
import java.io.RandomAccessFile;
import java.util.Scanner;

/**
 * Reads words and measures files.
 */
public final class OtherResources {

  /**
   * Reads the first word of a text.
   *
   * @param text the text
   * @return the first word
   */
  public String readWord(String text) {
    try (Scanner scanner = new Scanner(text)) {
      return scanner.next();
    }
  }

  /**
   * Gives the length of a file.
   *
   * @param file the file
   * @return the length in bytes
   * @throws IOException if the file cannot be opened or read
   */
  public long measureFile(File file) throws IOException {
    RandomAccessFile handle = new RandomAccessFile(file, "r");
    try {
      return handle.length();
    } finally {
      handle.close();
    }
  }
}
