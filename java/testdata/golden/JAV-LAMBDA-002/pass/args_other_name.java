// java-kind: library

package com.example;

import java.util.function.Function;

public class ArgsOtherName {
    Function<String, Integer> parser(String y) {
        return x -> Integer.parseInt(y);
    }
}
