package com.example;

import java.util.function.Function;

public class NoKindLine {
    Function<String, Integer> parser() {
        return x -> Integer.parseInt(x);
    }
}
