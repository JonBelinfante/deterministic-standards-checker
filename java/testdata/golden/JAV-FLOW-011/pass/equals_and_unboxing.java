// java-kind: library

package com.example;

import java.util.Objects;

public class EqualsAndUnboxing {
    boolean viaEquals(Integer a, Integer b) {
        return a.equals(b);
    }

    boolean viaObjects(Integer a, Integer b) {
        return Objects.equals(a, b);
    }

    boolean viaUnboxing(Integer a, Integer b) {
        return a.intValue() == b.intValue();
    }
}
