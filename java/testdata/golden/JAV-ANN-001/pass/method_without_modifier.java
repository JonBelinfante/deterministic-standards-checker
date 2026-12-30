// java-kind: library

package com.example;

/** Holder. */
public interface MethodWithoutModifier {
    /** Finds. */
    @Nullable String find(String key);

    /** Finds. */
    @Deprecated @Nullable String findTwo(String key);

    /** Finds. */
    @Nullable <T> T findOf(Class<T> type);
}
