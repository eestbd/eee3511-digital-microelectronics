# Step 0 supplemental final post-route STA, read-only.
# Invoke on the official server after the designated ORFS run has completed:
#   source /home/OpenROAD-flow-scripts/env.sh
#   export STA_VARIANT=<variant> STA_ODB=<6_final.odb> STA_SDC=<6_final.sdc>
#   export STA_SPEF=<6_final.spef>
#   nice -n 19 openroad -threads 2 -exit critical_paths.tcl
# The native final ODB/SDC/SPEF must be from the SAME variant; verify hashes first.
# Same Nangate45 liberty as the official finish report.
# No implementation stages or DB writes are performed. Compare global slack with
# original 6_report.json before using targeted timing values in the report.

proc required_file {name} {
    if {![info exists ::env($name)] || $::env($name) eq ""} {
        error "Missing mandatory environment variable $name"
    }
    set result $::env($name)
    if {![file isfile $result] || [file size $result] == 0} {
        error "Not a nonempty regular file for $name: $result"
    }
    return [file normalize $result]
}
proc fullname {obj} {
    if {[llength [info commands get_full_name]] != 0} {
        return [get_full_name $obj]
    }
    if {[llength [info commands sta::get_full_name]] != 0} {
        return [sta::get_full_name $obj]
    }
    error "OpenSTA get_full_name not available; no name-based path classification possible"
}

if {![info exists ::env(STA_VARIANT)] || $::env(STA_VARIANT) eq ""} {
    error "Missing mandatory STA_VARIANT"
}
set odb [required_file STA_ODB]
set sdc [required_file STA_SDC]
set spef [required_file STA_SPEF]
set lib /home/OpenROAD-flow-scripts/flow/platforms/nangate45/lib/NangateOpenCellLibrary_typical.lib
if {![file isfile $lib] || [file size $lib] == 0} {
    error "Missing Nangate45 liberty $lib"
}
puts "SUPPLEMENTAL FINAL POST-ROUTE STA VARIANT=$::env(STA_VARIANT)"
puts "ODB=$odb"
puts "SDC=$sdc"
puts "SPEF=$spef"
puts "LIBERTY=$lib"
puts "READ ONLY (no DB or netlist writes)"
read_liberty $lib
read_db $odb
read_sdc $sdc
read_spef $spef
set_propagated_clock [all_clocks]
puts "CLOCKS=[llength [all_clocks]]"
if {[llength [all_clocks]] != 1} { error "Expected one core_clock" }
foreach clock [all_clocks] {
    puts "CLOCK [fullname $clock]"
}
if {[fullname [lindex [all_clocks] 0]] ne "core_clock"} {
    error "Post-route clock name does not match constraint.sdc"
}

# Start with measured full-design paths, then worst reg-to-reg and near-critical
# paths. Six decimals prevent a signed violation from being hidden by rounding.
# The fields list provides net names, pin names, fanout, slew, and load.
set fields {slew cap fanout input_pin net}
puts "===== GLOBAL_MAX_SETUP (5 near-critical endpoints max) ====="
report_checks -path_delay max -format full_clock_expanded -fields $fields -digits 6 -group_path_count 5 -endpoint_path_count 1 -sort_by_slack
puts "===== GLOBAL_MIN_HOLD (5 near-critical endpoints max) ====="
report_checks -path_delay min -format full_clock_expanded -fields $fields -digits 6 -group_path_count 5 -endpoint_path_count 1 -sort_by_slack

# Do NOT query a wildcard built from assumed DFF instance names. Use OpenSTA's
# actual register output/data pin objects; classify their printed physical
# names by the RTL register stems and Yosys mapped sequential naming suffix.
# Old Part 1 actual report exemplified a_reg[0]$_DFF_PN0_/Q. If mapped names
# are unlike this convention, this script prints the actual names and fails
# rather than falsely assigning a timing report to a loop.
proc register_stem {name} {
    # Backslash escapes may appear in printed escaped-Verilog names. Remove only
    # escapes for classification; actual pin object (not string) is used by STA.
    set candidate [string map {\\ ""} $name]
    if {[regexp {(^|/)(q_prev|q|S|R|op_r|Result)(\[[0-9]+\])?\$_[[:alnum:]_]+_/([^/]+)$} $candidate full slash stem index pin]} {
        return $stem
    }
    return ""
}
set stems {q q_prev S R op_r Result}
foreach stem $stems {
    set outpins($stem) [list]
    set datapins($stem) [list]
}
set reg_outputs [all_registers -output_pins]
set reg_data [all_registers -data_pins]
puts "REGISTER_OUTPUT_PIN_TOTAL [llength $reg_outputs]"
puts "REGISTER_DATA_PIN_TOTAL [llength $reg_data]"
puts "===== REGISTER_OUTPUT_PIN_CLASSIFICATION ====="
foreach pin $reg_outputs {
    set name [fullname $pin]
    set stem [register_stem $name]
    puts [format "REG_OUTPUT %-8s %s" $stem $name]
    if {$stem ne "" && [regexp {/(Q|QN)$} $name]} { lappend outpins($stem) $pin }
}
puts "===== REGISTER_DATA_PIN_CLASSIFICATION ====="
foreach pin $reg_data {
    set name [fullname $pin]
    set stem [register_stem $name]
    puts [format "REG_DATA   %-8s %s" $stem $name]
    if {$stem ne "" && [regexp {/D$} $name]} { lappend datapins($stem) $pin }
}
puts "===== MATCHED_REGISTER_PIN_COUNTS ====="
set missing [list]
foreach stem $stems {
    puts "MATCH $stem output=[llength $outpins($stem)] data=[llength $datapins($stem)]"
    if {[llength $outpins($stem)] == 0 || [llength $datapins($stem)] == 0} {
        lappend missing $stem
    }
}
if {[llength $missing] != 0} {
    error "Could not classify all required register stems: $missing. Review actual names and adapt the classifier; do not claim loop coverage."
}

proc setup_paths {title from_pins to_pins group_count} {
    if {[llength $from_pins] == 0 || [llength $to_pins] == 0} {
        error "Empty endpoint collection for $title"
    }
    puts "===== $title ====="
    puts "FROM_PIN_COUNT=[llength $from_pins] TO_PIN_COUNT=[llength $to_pins]"
    report_checks -path_delay max -from $from_pins -to $to_pins \
        -format full_clock_expanded -fields $::fields -digits 6 \
        -group_path_count $group_count -endpoint_path_count 1 -sort_by_slack
}
puts "===== CLASSIFIED TIMING PATHS ====="
setup_paths REG_TO_REG_MAX $reg_outputs $reg_data 5
# CALC: Booth recode/window and shifted multiplicand feed the 32-bit accumulator.
setup_paths CALC_ALL_TO_R [concat $outpins(q) $outpins(q_prev) $outpins(S) $outpins(R)] $datapins(R) 5
setup_paths CALC_PP_Q_TO_R [concat $outpins(q) $outpins(q_prev)] $datapins(R) 3
setup_paths CALC_PP_S_TO_R $outpins(S) $datapins(R) 3
setup_paths CALC_R_FEEDBACK $outpins(R) $datapins(R) 3
# DONE: 41-bit final arithmetic, saturation, and Result register enable logic.
setup_paths DONE_ALL_TO_RESULT [concat $outpins(Result) $outpins(R) $outpins(op_r)] $datapins(Result) 5
setup_paths DONE_R_TO_RESULT $outpins(R) $datapins(Result) 3
setup_paths DONE_OP_TO_RESULT $outpins(op_r) $datapins(Result) 3
setup_paths DONE_RESULT_FEEDBACK $outpins(Result) $datapins(Result) 3
puts "SUPPLEMENTAL_STA_COMPLETE"
