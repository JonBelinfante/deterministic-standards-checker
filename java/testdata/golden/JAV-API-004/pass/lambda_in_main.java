// java-kind: application

package com.example;

public class LambdaInMain {
    public static void main(String[] args) {
        Runnable stop = () -> System.exit(1);
        stop.run();
    }
}
