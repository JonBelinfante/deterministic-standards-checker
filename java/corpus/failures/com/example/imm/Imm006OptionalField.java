// java-kind: library
// A library with a field of type Optional.

package com.example.imm;

import java.util.Optional;

/**
 * A user of a service, who may have a nickname.
 */
public final class Imm006OptionalField {

  private final String name;
  private final Optional<String> nickname;

  /**
   * Creates a user.
   *
   * @param name the full name
   * @param nickname the nickname, or an empty text if there is none
   */
  public Imm006OptionalField(String name, String nickname) {
    this.name = name;
    this.nickname = Optional.of(nickname).filter(text -> !text.isEmpty());
  }

  /**
   * Gets the name to show on screen.
   *
   * @return the nickname if there is one, and the full name if not
   */
  public String getDisplayName() {
    return nickname.orElse(name);
  }
}
