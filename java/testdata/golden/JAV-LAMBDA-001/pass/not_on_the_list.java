// java-kind: library

package com.example;

public class NotOnTheList {
    Comparable<String> make() {
        return new Comparable<String>() {
            @Override
            public int compareTo(String a) {
                return 1;
            }
        };
    }
}
