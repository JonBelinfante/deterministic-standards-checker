// java-kind: library

package com.example;

public class LoopInLambda {
    void collect(Runnable[] jobs, String part, int times) {
        jobs[0] = () -> {
            String text = "";
            for (int round = 0; round < times; round++) {
                text += part;
            }
        };
    }
}
