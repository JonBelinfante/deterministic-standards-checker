// java-kind: library

package com.example;

public class SameLine {
    public void run(Runnable first, Runnable second) {
        Thread[] pair = {new Thread(first), new Thread(second)};
    }
}
