// java-kind: library

package com.example;

import java.util.function.Function;

public class DiamondNew {
    static class Box<T> {
        Box(T value) {
        }
    }

    Function<String, Box<String>> maker() {
        return x -> new Box<>(x);
    }
}
