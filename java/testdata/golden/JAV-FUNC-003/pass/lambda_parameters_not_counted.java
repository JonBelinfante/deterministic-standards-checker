// java-kind: library

package com.example;

public class LambdaParametersNotCounted {
    public void run() {
        SixArguments action = (first, second, third, fourth, fifth, sixth) -> first;
    }
}
