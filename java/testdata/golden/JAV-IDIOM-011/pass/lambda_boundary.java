// java-kind: library

package com.example;

public class LambdaBoundary {
    private String text = "";

    void collect(Runnable[] jobs, String part, int times) {
        for (int round = 0; round < times; round++) {
            jobs[round] = () -> {
                text += part;
            };
        }
    }
}
