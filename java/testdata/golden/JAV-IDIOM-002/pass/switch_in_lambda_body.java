// java-kind: library

package com.example;

import java.util.function.Function;

public class SwitchInLambdaBody {
    private final Function<Integer, Integer> picker = code -> {
        switch (code) {
            case 1 -> {
                return 10;
            }
            default -> {
                return 0;
            }
        }
    };
}
