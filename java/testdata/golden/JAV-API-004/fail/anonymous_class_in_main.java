// java-kind: application

package com.example;

public class AnonymousClassInMain {
    public static void main(String[] args) {
        Runnable stop = new Runnable() {
            @Override
            public void run() {
                System.exit(1);
            }
        };
        stop.run();
    }
}
