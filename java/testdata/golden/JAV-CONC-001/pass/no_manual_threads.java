// java-kind: library

package com.example;

import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;

public class NoManualThreads {
    public void run(Runnable task) {
        try (ExecutorService executor = Executors.newVirtualThreadPerTaskExecutor()) {
            executor.submit(task);
        }
    }
}
