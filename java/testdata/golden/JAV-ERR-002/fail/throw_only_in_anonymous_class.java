// java-kind: library

package com.example;

public class ThrowOnlyInAnonymousClass {
    public void run() {
        try {
            work();
        } catch (Exception e) {
            Runnable task = new Runnable() {
                @Override
                public void run() {
                    throw new IllegalStateException("failed");
                }
            };
            task.run();
        }
    }

    private void work() {
    }
}
