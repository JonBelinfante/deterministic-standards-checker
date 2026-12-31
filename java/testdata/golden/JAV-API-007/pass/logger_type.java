// java-kind: library

package com.example;

public class ConsoleLogger {
    static {
        System.out.println("ready");
    }

    public void log(String text, Exception error) {
        System.out.println(text);
        System.err.printf("%s", text);
        error.printStackTrace(System.err);
    }

    private static final class Line {
        void show(String text) {
            Runnable task = () -> System.out.print(text);
            task.run();
        }
    }
}
