// java-kind: library

package com.example;

public class ThisGetRuntime {
    private Runtime getRuntime() {
        return Runtime.getRuntime();
    }

    public void install(Runnable task) {
        this.getRuntime().addShutdownHook(new Thread(task));
    }
}
