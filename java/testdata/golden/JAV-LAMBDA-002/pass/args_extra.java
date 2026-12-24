// java-kind: library

package com.example;

import java.util.function.Function;

public class ArgsExtra {
    Function<String, Integer> parser() {
        return x -> Integer.parseInt(x, 16);
    }
}
