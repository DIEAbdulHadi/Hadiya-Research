# frozen_string_literal: true


$LOAD_PATH.unshift ENV.fetch("KDLRB_LIB")
require "kdl"

require 'minitest'
Minitest.load_plugins

require "minitest/autorun"
