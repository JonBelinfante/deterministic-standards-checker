// java-kind: library

package com.example;

public class ChainingNames {
    public String flatMap(String mapper) {
        return mapper;
    }

    public void andThen(Runnable first, Runnable second) {
    }

    public String orElse(String other) {
        return other;
    }

    public void orElse() {
    }
}
