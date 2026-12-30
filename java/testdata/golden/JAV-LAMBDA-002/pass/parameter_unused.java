// java-kind: library

package com.example;

import java.util.function.Function;

public class ParameterUnused {
    Function<String, Integer> counter() {
        return x -> count();
    }

    int count() {
        return 0;
    }
}
