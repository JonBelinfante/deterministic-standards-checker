// java-kind: library

package com.example;

public class EmptyBodyAfterLoops {
    void run(boolean ready, int[] values) {
        for (int i = 0; i < 3; i++)
            ;
        for (int value : values)
            ;
        while (ready)
            ;
        do
            ;
        while (ready);
    }
}
