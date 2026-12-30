// java-kind: library

package com.example;

import java.util.function.BiFunction;

public class ArgsMissing {
    BiFunction<String, String, Integer> parser() {
        return (a, b) -> Integer.parseInt(a);
    }
}
