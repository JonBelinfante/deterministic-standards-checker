// java-kind: library
// A library that reads a private field by reflection after calling setAccessible.

package com.example.api;

import java.lang.reflect.Field;

/**
 * Reads the fields of objects by name.
 */
public final class Api006SetAccessible {

  private Api006SetAccessible() {
  }

  /**
   * Reads a field of an object, even a private one.
   *
   * @param target the object to read from
   * @param fieldName the name of the field
   * @return the value of the field
   * @throws ReflectiveOperationException if the field does not exist or cannot be read
   */
  public static Object readField(Object target, String fieldName)
      throws ReflectiveOperationException {
    Field field = target.getClass().getDeclaredField(fieldName);
    field.setAccessible(true);
    return field.get(target);
  }
}
