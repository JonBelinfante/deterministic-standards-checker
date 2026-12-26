// java-kind: library

package com.example;

public class TwoPartQualified {
    private static class Worker extends Other.Thread {
    }

    public Object create(Runnable task) {
        return new Other.Thread(task);
    }
}
