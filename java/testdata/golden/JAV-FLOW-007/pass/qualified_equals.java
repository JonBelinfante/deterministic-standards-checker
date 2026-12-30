// java-kind: library

package com.example;

public class QualifiedEquals {
    private final Request request = new Request();

    void run() {
        if (request.name.equals("add")) {
            step();
        } else if (request.name.equals("remove")) {
            step();
        } else if (request.name.equals("list")) {
            step();
        } else if (request.name.equals("clear")) {
            step();
        }
    }

    void step() {
    }

    static class Request {
        String name = "";
    }
}
