// java-kind: library

package com.example;

public class QualifiedOtherPackage {
    private static com.example.text.SimpleDateFormat first =
            new com.example.text.SimpleDateFormat();
    private static Other.SimpleDateFormat second = new Other.SimpleDateFormat();
}
