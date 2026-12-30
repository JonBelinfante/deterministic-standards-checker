// java-kind: library

package com.example;

public class NoDefault {
    String name(int code) {
        String label = "none";
        switch (code) {
            case 1 -> label = "one";
            case 2 -> label = "two";
        }
        return label;
    }
}
