// java-kind: library

package com.example;

public class Lookalikes {
    public void run(Worker worker) {
        System.out.println("exit");
        int cpus = Runtime.getRuntime().availableProcessors();
        Runtime.getRuntime().addShutdownHook(new Thread());
        worker.exit(1);
        worker.halt();
        this.exit(1);
        exit(2);
    }

    private void exit(int code) {
    }
}
