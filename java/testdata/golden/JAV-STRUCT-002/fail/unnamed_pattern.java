// java-kind: library

package com.example;

public class UnnamedPattern {
    record Box(Object value) { }

    boolean isBox(Object o) {
        return o instanceof Box(_);
    }
}
