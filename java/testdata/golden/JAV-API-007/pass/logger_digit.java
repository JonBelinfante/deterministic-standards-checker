// java-kind: library

package com.example;

public class ConsoleLogger2 {
    public void log(String text) {
        System.out.println(text);
    }
}

class File_Logger_ {
    void log(String text) {
        System.err.println(text);
    }
}
