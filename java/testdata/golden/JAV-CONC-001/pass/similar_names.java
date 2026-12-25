// java-kind: library

package com.example;

public class SimilarNames {
    private final ThreadLocal<String> local = new ThreadLocal<>();
    private final ThreadGroup group = new ThreadGroup("workers");

    private static final class Counter extends ThreadLocal<Integer> {
    }
}
