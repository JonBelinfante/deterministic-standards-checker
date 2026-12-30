// java-kind: library

package com.example;

public class WithPrimitive {
    boolean plainFirst(int plain, Integer boxed) {
        return plain == boxed;
    }

    boolean boxedFirst(Integer boxed, int plain) {
        return boxed != plain;
    }
}
