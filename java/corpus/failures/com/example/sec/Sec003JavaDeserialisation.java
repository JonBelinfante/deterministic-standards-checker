// java-kind: library
// A library that reads an object from a file with ObjectInputStream.

package com.example.sec;

import java.io.IOException;
import java.io.ObjectInputStream;
import java.nio.file.Files;
import java.nio.file.Path;

/**
 * Loads saved games.
 */
public final class Sec003JavaDeserialisation {

  /**
   * Loads the state of a game.
   *
   * @param file the file the game was saved in
   * @return the saved state
   * @throws IOException if the file cannot be read
   * @throws ClassNotFoundException if the class of the saved state is missing
   */
  public static Object loadGame(Path file) throws IOException, ClassNotFoundException {
    try (ObjectInputStream input = new ObjectInputStream(Files.newInputStream(file))) {
      return input.readObject();
    }
  }
}
