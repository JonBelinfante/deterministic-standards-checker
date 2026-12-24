// java-kind: library

package com.example;

import java.util.function.BiFunction;

public class NewTypeTwoParams {
    record Pair(String first, String second) {
    }

    BiFunction<String, String, Pair> maker() {
        return (a, b) -> new Pair(a, b);
    }
}
