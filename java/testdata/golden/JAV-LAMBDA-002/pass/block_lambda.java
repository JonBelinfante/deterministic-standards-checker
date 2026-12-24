// java-kind: library

package com.example;

import java.util.function.Function;

public class BlockLambda {
    Function<String, Integer> parser() {
        return x -> {
            return Integer.parseInt(x);
        };
    }
}
