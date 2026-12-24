// java-kind: library

package com.example;

import java.util.function.Function;

public class TwoLambdasOneLine {
    void use(Function<String, Integer> first, Function<String, Integer> second) {
    }

    void run() {
        use(x -> Integer.parseInt(x), y -> Integer.parseInt(y));
    }
}
