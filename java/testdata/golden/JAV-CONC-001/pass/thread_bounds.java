// java-kind: library

package com.example;

import java.util.List;

public class ThreadBounds<T extends Thread> {
    public int count(List<? extends Thread> threads) {
        return threads.size();
    }
}
