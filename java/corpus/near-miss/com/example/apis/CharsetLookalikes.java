// java-kind: library
// A library with a getBytes() that is not of a String, a String of characters and named charsets.

package com.example.apis;

import java.io.BufferedReader;
import java.io.File;
import java.io.FileReader;
import java.io.IOException;
import java.nio.charset.StandardCharsets;

/**
 * Reads messages that arrive in chunks.
 */
public final class CharsetLookalikes {

  /**
   * A piece of a message.
   *
   * @param content the bytes of the piece
   */
  public record Chunk(byte[] content) {

    /**
     * Gives a copy of the bytes.
     *
     * @return the copy
     */
    public byte[] getBytes() {
      return content.clone();
    }
  }

  /**
   * Measures a chunk.
   *
   * @param chunk the chunk
   * @return its size in bytes
   */
  public static int measureChunk(Chunk chunk) {
    return chunk.getBytes().length;
  }

  /**
   * Decodes a chunk.
   *
   * @param chunk the chunk
   * @return its text
   */
  public static String decodeChunk(Chunk chunk) {
    return new String(chunk.getBytes(), StandardCharsets.UTF_8);
  }

  /**
   * Joins letters into a word.
   *
   * @param letters the letters
   * @return the word
   */
  public static String joinLetters(char[] letters) {
    return new String(letters);
  }

  /**
   * Counts the lines of a file of messages.
   *
   * @param file the file
   * @return the number of lines
   * @throws IOException if the file cannot be read
   */
  public static long countLines(File file) throws IOException {
    try (FileReader source = new FileReader(file, StandardCharsets.UTF_8);
        BufferedReader reader = new BufferedReader(source)) {
      return reader.lines().count();
    }
  }
}
