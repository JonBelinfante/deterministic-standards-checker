// java-kind: library

package com.example;

public class TryResourceBadName {
    void run() {
        try (var Bad_Name = open()) {
        }
    }
}
