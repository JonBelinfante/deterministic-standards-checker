---
name: java-standard
description: Write or change Java so it conforms to the house Java standard (135 rules checked by a deterministic checker). Use whenever you create, edit or review a .java file, before writing any code, and when asked what the Java standard requires.
---

# The Java standard

The checker judges whether Java is **written to a house standard**. It never compiles, runs or evaluates the file, and never judges whether the code works. Every rule is decided from the one file alone, and the same file always gets the same verdict. The only settings are three numbers (the file length, and the method names and instance fields of a class), and nothing in a file can switch a rule off, so do not add a comment or an annotation to silence a rule. The baseline is Java 21 without preview features.

The full text of every rule, with its reason and fix, is in `references/standard.md`. Read the section for the family that you are working in. Complete files that conform are in `references/examples/`.

## First: declare the kind

Line 1 of every file says what it is: `// java-kind: application`, `// java-kind: library` or `// java-kind: test`. The checker never guesses it, and the rules that apply depend on it. A file with no valid kind line is judged only by the rules for every kind, so fix that first.

- **application**: has exactly one `public static void main(String[] args)`, in its top-level type.
- **library**: has no `main`. An interface, a fixture and a helper are libraries.
- **test**: has no `main`, and its first top-level type is named `...Test`, `...Tests` or `...IT`. Some rules do not apply to a test, and TEST-001 and TEST-002 apply to a test alone.

## The shape of a file

1. The kind line, then any licence comment.
2. A `package` declaration whose folders match the folders of the file's path (STRUCT-009).
3. The imports: ordinary imports, a blank line, then static imports, each block sorted, no wildcard.
4. One top-level type, named like the file (`Name.java`), with Javadoc on every public member.
5. At most 500 lines, and no line over 100 characters.

## What the checker requires, by family

| Family | In short |
| --- | --- |
| STRUCT | The file parses as Java 21, with no newer syntax. Line 1 is the kind line. An application has one `main`, a library and a test have none. A package that matches the folder, one top-level type named like the file, overloads next to each other, at most 500 lines. |
| LAY | UTF-8 with no byte order mark, LF line endings, no tab, no trailing white space and one final newline. Lines of at most 100 characters. No bidirectional or control character, and a Unicode escape only inside a literal. One statement and one variable per line, `L` in upper case on a `long`, modifiers in the order of the Java Language Specification. |
| NAME | `UpperCamelCase` types, `lowerCamelCase` methods and variables, `UPPER_SNAKE_CASE` constants and enum constants, lower-case packages. ASCII identifiers only, no single-letter name, a test class ends in `Test`, `Tests` or `IT`, and a method name starts with a verb. |
| IMP | No wildcard import, no unused or redundant import, two sorted blocks (ordinary, then static) with one blank line between them, and nothing from `sun.`, `com.sun.` or `jdk.internal.`. |
| TYPE | Declare the interface (`List`, not `ArrayList`), write no raw type, use the diamond, and put array brackets on the type (`String[] args`). |
| FUNC | At most complexity 8, 40 lines, 5 parameters, nesting 3 and 4 `return` statements in a method. A `boolean` parameter does not steer the method. |
| NUM | A number other than -1, 0, 1 and 2 has a name: a `static final` field or a `final` local. |
| FLOW | Braces on every body. No nested `?:`, no `== true`, no `==` on a string literal or on two boxed values, no empty statement, no assignment in a condition, no `return;` at the end of a `void` method. A `switch` over strings or an enum has a `default`, or covers every constant. |
| IDIOM | Arrow `switch`, `return switch`, pattern `instanceof` and pattern `switch`, text blocks, records, enhanced `for`, and no `+=` on a `String` in a loop. |
| LAMBDA | A lambda, not an anonymous class, for a functional interface. A method reference where a lambda only passes its parameters on. At most 6 calls in a stream chain. |
| CLS | At most 15 method names and 10 instance fields in a class. No `Util`, `Helper` or `Misc` type name. `equals` with `hashCode`, `@Override` where it applies, no unused private member, a `serialVersionUID` on a serialisable class. |
| ERR | No empty `catch`, no `catch (Exception)` that swallows, no `printStackTrace()`, no `throws Exception`. Keep the cause when you rethrow, close resources with try-with-resources, and leave no `return` in a `finally`. |
| IMM | A field is `final` where it can be, no public or static mutable field, no mutable collection in a `static final`, no collection returned for the caller to change, and no `Optional` field or parameter. |
| OPT | Return `Optional` for a missing result, not `null`, and an empty collection, not `null`. No `x != null ? x : d`, no chain of null tests, no `map.get(k) != null`. |
| API | No `Vector`, `Hashtable`, `Stack`, `StringBuffer`, `Date` or `Calendar`, no `finalize`, no `exec`, no `setAccessible`, no `new Integer(...)`. `System.exit` only in `main`. A library prints nothing. Name the locale and the character set, and keep a format string constant. |
| CONC | No `new Thread` and no `extends Thread`, no `synchronized` public method, no shared `SimpleDateFormat`, and `wait` only inside a loop. |
| DOC | Javadoc on every public API, with a first sentence, one `@param` for each parameter in order, `@return`, a `@throws` for each declared exception, and no `@author`. A Javadoc comment only before a declaration. |
| CMT | No commented-out code. A to-do is `TODO(ABC-123): text`. No `NOSONAR`, `NOPMD` or formatter marker, and no `@SuppressWarnings`. |
| ANN | Each annotation before the modifiers, on a line of its own, without parentheses when it has no argument, without `value =`, and without braces for a single element. |
| SEC | No key or initialisation vector written in the source, no `MD5` or `SHA-1` digest, no `ObjectInputStream`, and no query built from a value. |
| TEST | A `@Disabled` or `@Ignore` test gives a reason. A test never calls `Thread.sleep`. |

## Fixed numbers

Complexity 8. File 500 lines (tunable). Method 40 lines. Parameters 5. Nesting 3. Returns 4. Class 15 method names (tunable) and 10 instance fields (tunable). Numbers -1, 0, 1 and 2 need no name. Lines 100 characters. A chain of 4 literal comparisons is a `switch`, a chain of 3 `instanceof` tests is a pattern `switch`, and a stream chain has at most 6 calls after its source.

## Where the root is

The checker is given a root, `--root DIR`, and judges a file by its path below it. Name the source root, the folder above the first folder of the package (`src/main/java`), so that the path of `com/example/Order.java` ends with the package `com.example` (STRUCT-009).

## An application that conforms

The text between the fences is a whole file. It is the first reference file, `com/example/comfort/ReportRunner.java`.

```java
// java-kind: application
// Comfort reference file: an application that reads a file of "region,amount" lines and
// prints the total for each region. It shows input checks, a map and a method reference.

package com.example.comfort;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.Map;
import java.util.TreeMap;

/**
 * Totals sales by region and prints the report.
 */
public final class ReportRunner {

  private static final String SEPARATOR = ",";
  private static final int FIELD_COUNT = 2;
  private static final int EXIT_USAGE = 2;
  private static final int EXIT_BAD_INPUT = 1;

  /**
   * Reads the sales file named by the first argument and prints one line for each region.
   *
   * @param args one argument: the path of the sales file
   */
  public static void main(String[] args) {
    if (args.length != 1) {
      System.err.println("usage: ReportRunner SALES_FILE");
      System.exit(EXIT_USAGE);
    }
    try {
      Map<String, Long> totals = calculateRegionTotals(Path.of(args[0]));
      printReport(totals);
    } catch (IOException | IllegalArgumentException e) {
      System.err.println("cannot build the report: " + e.getMessage());
      System.exit(EXIT_BAD_INPUT);
    }
  }

  private static Map<String, Long> calculateRegionTotals(Path file) throws IOException {
    Map<String, Long> totals = new TreeMap<>();
    for (String line : Files.readAllLines(file)) {
      if (!line.isBlank()) {
        addLine(totals, line);
      }
    }
    return totals;
  }

  private static void addLine(Map<String, Long> totals, String line) {
    String[] fields = line.split(SEPARATOR);
    if (fields.length != FIELD_COUNT) {
      throw new IllegalArgumentException("not a region and an amount: " + line);
    }
    totals.merge(fields[0].strip(), Long.parseLong(fields[1].strip()), Long::sum);
  }

  private static void printReport(Map<String, Long> totals) {
    totals.forEach((region, amount) -> System.out.println(region + ": " + amount));
    long grandTotal = totals.values().stream().mapToLong(Long::longValue).sum();
    System.out.println("total: " + grandTotal);
  }
}
```

## A library that conforms

It is the second reference file, `com/example/comfort/OrderPricer.java`.

```java
// java-kind: library
// Comfort reference file: a library class that prices an order. It shows a constant for every
// number, a nested record, Javadoc on the public API and a final field set in the constructor.

package com.example.comfort;

import java.math.BigDecimal;
import java.math.RoundingMode;
import java.util.List;
import java.util.Objects;

/**
 * Prices an order: the sum of its lines, less a discount for a large order, plus tax.
 */
public final class OrderPricer {

  private static final BigDecimal DISCOUNT_THRESHOLD = new BigDecimal("100");
  private static final BigDecimal DISCOUNT_RATE = new BigDecimal("0.10");
  private static final int MONEY_SCALE = 2;

  private final BigDecimal taxRate;

  /**
   * Creates a pricer.
   *
   * @param taxRate the tax as a fraction of the price after discount, such as 0.20
   */
  public OrderPricer(BigDecimal taxRate) {
    this.taxRate = Objects.requireNonNull(taxRate, "taxRate");
  }

  /**
   * One line of an order.
   *
   * @param description what is sold
   * @param quantity how many are sold
   * @param unitPrice the price of one
   */
  public record OrderLine(String description, int quantity, BigDecimal unitPrice) {

    /**
     * Calculates the price of the line before discount and tax.
     *
     * @return the unit price times the quantity
     */
    public BigDecimal calculateSubtotal() {
      return unitPrice.multiply(BigDecimal.valueOf(quantity));
    }
  }

  /**
   * Calculates what a customer pays for an order.
   *
   * @param lines the lines of the order
   * @return the total with discount and tax, rounded to two places
   */
  public BigDecimal calculateTotal(List<OrderLine> lines) {
    BigDecimal discounted = applyDiscount(calculateNet(lines));
    BigDecimal tax = discounted.multiply(taxRate);
    return discounted.add(tax).setScale(MONEY_SCALE, RoundingMode.HALF_UP);
  }

  private BigDecimal calculateNet(List<OrderLine> lines) {
    return lines.stream()
        .map(OrderLine::calculateSubtotal)
        .reduce(BigDecimal.ZERO, BigDecimal::add);
  }

  private BigDecimal applyDiscount(BigDecimal net) {
    if (net.compareTo(DISCOUNT_THRESHOLD) < 0) {
      return net;
    }
    return net.subtract(net.multiply(DISCOUNT_RATE));
  }
}
```

## A test that conforms

It is the third reference file, `com/example/comfort/OrderPricerTest.java`.

```java
// java-kind: test
// Comfort reference file: the tests of OrderPricer. It shows test names with an underscore and
// no main, and the same layout rules as the code it tests.

package com.example.comfort;

import java.math.BigDecimal;
import java.util.List;
import org.junit.jupiter.api.Test;

import static org.junit.jupiter.api.Assertions.assertEquals;

final class OrderPricerTest {

  private final OrderPricer pricer = new OrderPricer(new BigDecimal("0.20"));

  @Test
  void calculateTotal_addsTaxToASmallOrder() {
    OrderPricer.OrderLine line = new OrderPricer.OrderLine("pen", 3, new BigDecimal("2.50"));
    BigDecimal total = pricer.calculateTotal(List.of(line));
    assertEquals(new BigDecimal("9.00"), total);
  }

  @Test
  void calculateTotal_takesTenPercentOffALargeOrder() {
    OrderPricer.OrderLine line = new OrderPricer.OrderLine("desk", 4, new BigDecimal("30.00"));
    BigDecimal total = pricer.calculateTotal(List.of(line));
    assertEquals(new BigDecimal("129.60"), total);
  }

  @Test
  void calculateTotal_isZeroForAnOrderWithNoLines() {
    BigDecimal total = pricer.calculateTotal(List.of());
    assertEquals(new BigDecimal("0.00"), total);
  }
}
```

## After writing

Run the checker (see the `java-check` skill) on every file that you wrote or changed, and fix each finding. Do not tell the user that the code conforms until the exit code is 0.
