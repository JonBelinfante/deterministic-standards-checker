// java-kind: library

package com.example;

public class LoopInClass {
    void collect(Runnable[] jobs, String part, int times) {
        jobs[0] = new Runnable() {
            @Override
            public void run() {
                String text = "";
                for (int round = 0; round < times; round++) {
                    text += part;
                }
            }
        };
    }
}
